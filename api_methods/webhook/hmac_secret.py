

import hmac, hashlib, json
## -- HMAC


WEBHOOK_SECRET = b"supersecret"


def compute_sig(body: bytes, timestamp: str) -> str:
    signed_content = "{}.".format(timestamp).encode() + body
    return hmac.new(WEBHOOK_SECRET, signed_content, hashlib.sha256).hexdigest()

def verify(body: bytes, sig: str, ts: str) -> bool:
    expected = hmac.new(WEBHOOK_SECRET, f"{ts}.".encode() + body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, sig)