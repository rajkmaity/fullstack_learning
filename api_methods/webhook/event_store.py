import shelve
from datetime import datetime

EVENT_DB = "amazon_events"

def _is_duplicate(event_id: str) -> bool:
    with shelve.open(EVENT_DB) as db:
        return event_id in db
    
    
def _mark_processed(event_id: str, payload: dict):
    with shelve.open(EVENT_DB) as db:
        db[event_id] ={
            "payload": payload,
            "processed_at": datetime.utcnow().isoformat()
        }

