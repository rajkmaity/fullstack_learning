import requests
import json
import hmac
import hashlib
import time
import os
import glob
import sys

BASE = "http://127.0.0.1:8000"
SECRET = b"supersecret"


def send_webhook(payload: dict, event_id: str, event_type: str):
    """Send a signed webhook to the hub"""
    body = json.dumps(payload).encode()
    ts = str(int(time.time()))
    sig = hmac.new(SECRET, f"{ts}.".encode() + body, hashlib.sha256).hexdigest()
    headers = {
        "Content-Type": "application/json",
        "X-Signature": sig,
        "X-Event-Id": event_id,
        "X-Timestamp": ts,
        "X-Event-Type": event_type,
    }
    try:
        return requests.post(f"{BASE}/webhook/orders", data=body, headers=headers, timeout=5)
    except requests.exceptions.ConnectionError:
        print("  ❌ ERROR: Cannot connect to hub at", BASE)
        print("     Make sure main.py is running: uvicorn main:app --port 8000")
        sys.exit(1)


def separator(title: str):
    """Print a formatted section separator"""
    print(f"\n{'─'*70}\n  {title}\n{'─'*70}")


# ── Clean up shelve files from previous runs ────────────────────────
print("Cleaning up previous test data...")
for f in glob.glob("amazon_events*"):
    try:
        os.remove(f)
        print(f"  🗑  Removed stale DB file: {f}")
    except OSError:
        pass


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# STEP 1: Register 4 subscriber services for "order.paid"
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
separator("Step 1 · Register 4 downstream services")

services = [
    ("order.paid", f"{BASE}/warehouse/orders", "Warehouse"),
    ("order.paid", f"{BASE}/payment/charge", "Payment"),
    ("order.paid", f"{BASE}/email/confirmation", "Email"),
    ("order.paid", f"{BASE}/analytics/sales", "Analytics"),
]

for event_type, url, name in services:
    try:
        r = requests.post(
            f"{BASE}/webhook/subscribe",
            json={
                "event_type": event_type,
                "callback_url": url,
            },
            timeout=5
        )
        data = r.json()
        status = data.get("status", f"ERROR: {data}")
        print(f"  ✅ {name:12s} → {url}")
        print(f"     Status: {status}")
    except Exception as e:
        print(f"  ❌ {name:12s} — Error: {e}")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# STEP 2: Verify subscribers are registered
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
separator("Step 2 · List all subscribers")

try:
    r = requests.get(f"{BASE}/webhook/subscribers", timeout=5)
    subscribers = r.json()
    
    if not subscribers:
        print("  ⚠️  No subscribers found!")
    else:
        for event_type, urls in subscribers.items():
            print(f"\n  📌 Event Type: {event_type}")
            for idx, url in enumerate(urls, 1):
                print(f"     {idx}. {url}")
except Exception as e:
    print(f"  ❌ Error listing subscribers: {e}")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# STEP 3: Place an order (send order.paid webhook)
#         This triggers fan-out to all 4 services!
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
separator("Step 3 · 🛒 Customer places an order!")

order_payload = {
    "order_id": 42,
    "customer_email": "raj@example.com",
    "items": ["MacBook Pro", "AirPods"],
    "amount": 2499.99,
    "status": "paid",
}

try:
    r = send_webhook(order_payload, "evt_amazon_001", "order.paid")
    print(f"  📤 Webhook sent to hub")
    print(f"  📨 Hub response: {json.dumps(r.json(), indent=2)}")
    
    print()
    print("  ⏳ Waiting 2s for background fan-out to complete...")
    time.sleep(2)
    print("  ✅ Background tasks should have executed!")
    print()
    print("  Expected service actions:")
    print("     📦 WAREHOUSE: Start packing order #42")
    print("     💳 PAYMENT:   Charging card for order #42 — $2499.99")
    print("     📧 EMAIL:     Sending confirmation to raj@example.com for order #42")
    print("     📊 ANALYTICS: Recorded sale — order #42, amount=$2499.99")
except Exception as e:
    print(f"  ❌ Error sending webhook: {e}")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# STEP 4: Place another order
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
separator("Step 4 · 🛒 Second customer places an order!")

order_payload_2 = {
    "order_id": 43,
    "customer_email": "alice@example.com",
    "items": ["iPad Air"],
    "amount": 599.00,
    "status": "paid",
}

try:
    r = send_webhook(order_payload_2, "evt_amazon_002", "order.paid")
    print(f"  📤 Webhook sent to hub")
    print(f"  📨 Hub response: {json.dumps(r.json(), indent=2)}")
    
    print()
    print("  ⏳ Waiting 2s for fan-out...")
    time.sleep(2)
    print("  ✅ Fan-out complete!")
except Exception as e:
    print(f"  ❌ Error: {e}")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# STEP 5: Duplicate order (idempotency — should be ignored)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
separator("Step 5 · ♻️ Retry same order (network glitch simulation)")

try:
    r = send_webhook(order_payload_2, "evt_amazon_002", "order.paid")
    response_data = r.json()
    print(f"  📤 Same event sent again (evt_amazon_002)")
    print(f"  📨 Hub response: {json.dumps(response_data, indent=2)}")
    
    if response_data.get("status") == "duplicate_ignored":
        print()
        print("  ✅ SUCCESS! Duplicate was correctly ignored.")
        print("  ✅ No duplicate fan-out occurred.")
    else:
        print()
        print("  ⚠️  WARNING: Expected duplicate_ignored status")
except Exception as e:
    print(f"  ❌ Error: {e}")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# STEP 6: Check audit log
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
separator("Step 6 · 📋 Audit log - All processed events")

try:
    r = requests.get(f"{BASE}/webhook/events", timeout=5)
    events = r.json()
    
    print(f"\n  Total events processed: {len(events)}\n")
    
    for event_id in sorted(events.keys()):
        detail = events[event_id]
        payload = detail["payload"]
        processed_at = detail["processed_at"]
        
        print(f"  📌 Event ID: {event_id}")
        print(f"     Order #: {payload.get('order_id')}")
        print(f"     Amount: ${payload.get('amount')}")
        print(f"     Customer: {payload.get('customer_email')}")
        print(f"     Processed: {processed_at}")
        print()
except Exception as e:
    print(f"  ❌ Error fetching audit log: {e}")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# STEP 7: Health check
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
separator("Step 7 · 🏥 Health check")

try:
    r = requests.get(f"{BASE}/health", timeout=5)
    health = r.json()
    print(f"  Status: {health.get('status')}")
    print(f"  Timestamp: {health.get('timestamp')}")
except Exception as e:
    print(f"  ❌ Error: {e}")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Final Summary
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

print(f"\n{'═'*70}")
print("  ✅  Amazon order fan-out demo completed!")
print()
print("  Architecture:")
print("  ┌─────────────────────────────────────────────────────────┐")
print("  │           FastAPI Webhook Hub (main.py)                 │")
print("  │           Port: 8000                                    │")
print("  │                                                         │")
print("  │  /webhook/orders     ← receives webhook events          │")
print("  │         │                                               │")
print("  │         └─▶ Background fan-out to subscribers:          │")
print("  │             • /warehouse/orders   (📦 Warehouse)        │")
print("  │             • /payment/charge     (💳 Payment)          │")
print("  │             • /email/confirmation (📧 Email)            │")
print("  │             • /analytics/sales    (📊 Analytics)        │")
print("  │                                                         │")
print("  │  /webhook/subscribe   ← register subscribers            │")
print("  │  /webhook/subscribers ← list all subscribers            │")
print("  │  /webhook/events      ← audit log                       │")
print("  │  /health              ← health check                    │")
print("  └─────────────────────────────────────────────────────────┘")
print(f"{'═'*70}\n")