from fastapi import FastAPI, Request, Header, HTTPException, BackgroundTasks
from pydantic import BaseModel, HttpUrl

import hmac, json, time, logging, asyncio, uuid
from typing import Optional
from datetime import datetime
import httpx
import shelve

from event_store import _is_duplicate, _mark_processed, EVENT_DB
from hmac_secret import verify, compute_sig

## Logging

logging.basicConfig(level=logging.INFO, format= "%(asctime)s %(levelname)-8s %(message)s")
logger = logging.getLogger("amazon-demo")


app = FastAPI(title="Amazon order demo")


TIMESTAMP_TOLERANCE = 300
MAX_RETRIES = 3
INITIAL_BACKOFF = 1


## Subscribers
subscribers: dict[str, list[str]] = {}

class SubscribeRequest(BaseModel):
    event_type: str
    callback_url: HttpUrl
    

## outbound delivery

async def _deliver(url: str, payload: dict, event_type: str):
    body = json.dumps(payload).encode()
    ts = str(int(time.time()))
    sig = compute_sig(payload, event_type)
    headers = {
        "Content-Type": "application/json",
        "X-Signature": sig,
        "X-Timestamp": ts,
        "X-Event-Type": event_type,
        "X-Event-Id": str(uuid.uuid4()),
    }
    backoff = INITIAL_BACKOFF
    async with httpx.AsyncClient() as client:
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                resp = await client.post(url, content=body, headers=headers, timeout=10)
                if resp.status_code < 300:
                    logger.info("Delivered to %s (attempt %d)", url, attempt)
                    return
                logger.warning("%s returned %d (attempt %d)", url, resp.status_code, attempt)
            except Exception as exc:
                logger.error("Delivery to %s failed: %s (attempt %d)", url, exc, attempt)
            await asyncio.sleep(backoff)
            backoff *= 2
    logger.error("Gave up delivering to %s after %d attempts", url, MAX_RETRIES)
    
    
async def _fan_out(event_type: str, payload: dict):
    urls = subscribers.get(event_type, [])
    if urls:
        await asyncio.gather(*[_deliver(u, payload, event_type) for u in urls])

## WEBHOOK


@app.post("/webhook/orders")
async def receive_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    x_signature: Optional[str] = Header(default=None),
    x_event_id: Optional[str] = Header(default=None),
    x_timestamp: Optional[str] = Header(default=None),
    x_event_type: Optional[str] = Header(default=None),
):
    body = await request.body()

    if not x_signature:
        raise HTTPException(400, "Missing X-Signature")
    if not x_timestamp:
        raise HTTPException(400, "Missing X-Timestamp")

    expected = compute_sig(body, x_timestamp)
    if not hmac.compare_digest(expected, x_signature):
        raise HTTPException(401, "Invalid signature")

    try:
        ts = int(x_timestamp)
    except ValueError:
        raise HTTPException(400, "X-Timestamp must be a unix epoch integer")

    if abs(time.time() - ts) > TIMESTAMP_TOLERANCE:
        raise HTTPException(403, "Request too old")

    if not x_event_id:
        raise HTTPException(400, "Missing X-Event-Id")
    if _is_duplicate(x_event_id):
        logger.info(" Duplicate ignored: %s", x_event_id)
        return {"status": "duplicate_ignored", "event_id": x_event_id}

    payload = json.loads(body)
    event_type = x_event_type or payload.get("event_type", "unknown")

    _mark_processed(x_event_id, payload)
    logger.info("✅  Hub processed event %s  type=%s", x_event_id, event_type)

    # fan-out to all registered subscribers in the background
    background_tasks.add_task(_fan_out, event_type, payload)

    return {
        "status": "processed",
        "event_id": x_event_id,
        "event_type": event_type,
        "payload": payload,
    }
    
@app.post("/webhook/subscribe")
async def subscribe(req: SubscribeRequest):
    urls = subscribers.setdefault(req.event_type, [])
    url_str = str(req.callback_url)
    if url_str in urls:
        return {"status": "already_subscribed", "event_type": req.event_type}
    urls.append(url_str)
    logger.info("Subscribed %s → %s", req.event_type, url_str)
    return {"status": "subscribed", "event_type": req.event_type, "callback_url": url_str}


@app.get("/webhook/subscribers")
async def list_subscribers():
    return subscribers


@app.get("/webhook/events")
async def list_events():
    with shelve.open(EVENT_DB) as db:
        return {k: db[k] for k in db}




@app.get("/health")
async def health():
    return {"status": "ok", "timestamp": datetime.utcnow().isoformat()}




'''
######### Downstream Tasks ########

(warehouse, payment, email, analytics)
'''


@app.post("/warehouse/orders")
async def warehouse(
    request: Request,
    x_signature: Optional[str] = Header(default=None),
    x_timestamp: Optional[str] = Header(default=None),
):
    body = await request.body()
    if not verify(body, x_signature, x_timestamp):
        raise HTTPException(401, "Bad signature")
    payload = await request.json()
    logger.info("WAREHOUSE: Start packing order #%s", payload.get("order_id"))
    return {"service": "warehouse", "action": "packing_started", "order_id": payload.get("order_id")}


@app.post("/payment/charge")
async def payment(
    request: Request,
    x_signature: Optional[str] = Header(default=None),
    x_timestamp: Optional[str] = Header(default=None),
):
    body = await request.body()
    if not verify(body, x_signature, x_timestamp):
        raise HTTPException(401, "Bad signature")
    payload = await request.json()
    logger.info("PAYMENT: Charging card for order #%s — $%s",
                payload.get("order_id"), payload.get("amount"))
    return {"service": "payment", "action": "card_charged", "order_id": payload.get("order_id")}


@app.post("/email/confirmation")
async def email(
    request: Request,
    x_signature: Optional[str] = Header(default=None),
    x_timestamp: Optional[str] = Header(default=None),
):
    body = await request.body()
    if not verify(body, x_signature, x_timestamp):
        raise HTTPException(401, "Bad signature")
    payload = await request.json()
    logger.info("EMAIL: Sending confirmation to %s for order #%s",
                payload.get("customer_email"), payload.get("order_id"))
    return {"service": "email", "action": "confirmation_sent", "order_id": payload.get("order_id")}


@app.post("/analytics/sales")
async def analytics(
    request: Request,
    x_signature: Optional[str] = Header(default=None),
    x_timestamp: Optional[str] = Header(default=None),
):
    body = await request.body()
    if not verify(body, x_signature, x_timestamp):
        raise HTTPException(401, "Bad signature")
    payload = await request.json()
    logger.info("ANALYTICS: Recorded sale — order #%s, amount=$%s",
                payload.get("order_id"), payload.get("amount"))
    return {"service": "analytics", "action": "sale_recorded", "order_id": payload.get("order_id")}


