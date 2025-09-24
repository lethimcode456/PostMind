# analytics.py
from dateutil import parser
from datetime import datetime
import math

def compute_likes_per_hour(likes, posted_at_iso, checked_at_iso=None):
    checked_at_iso = checked_at_iso or datetime.utcnow().isoformat()
    posted = parser.isoparse(posted_at_iso)
    checked = parser.isoparse(checked_at_iso)
    hours = max((checked - posted).total_seconds() / 3600.0, 1/3600.0)
    return likes / hours

def summary_stats(rows):
    # rows: iterable of sqlite rows with likes_per_hour
    vals = [r["likes_per_hour"] for r in rows if r["likes_per_hour"]]
    if not vals:
        return {"count":0, "avg":0}
    return {"count": len(vals), "avg": sum(vals)/len(vals), "max": max(vals)}
