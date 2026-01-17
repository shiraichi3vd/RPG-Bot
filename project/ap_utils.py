import datetime as dt
from data.data import now_utc


# --- AP自動回復 ---
AP_RECOVER_MINUTES = 10  # 每幾分鐘回復 1 AP
AP_MAX_DEFAULT = 10

def sync_ap(p: dict) -> int:
    if not p:
        return 0

    max_ap = p.get("max_ap", AP_MAX_DEFAULT)
    cur_ap = p.get("ap", max_ap)

    now = now_utc()

    # 沒時間戳 → 初始化（但不補 AP）
    if not p.get("last_ap_ts"):
        p["last_ap_ts"] = now.isoformat()
        return 0

    last_dt = dt.datetime.fromisoformat(p["last_ap_ts"])
    if last_dt.tzinfo is None:
        last_dt = last_dt.replace(tzinfo=dt.timezone.utc)

    elapsed = now - last_dt
    step = dt.timedelta(minutes=AP_RECOVER_MINUTES)

    gained = int(elapsed.total_seconds() // step.total_seconds())

    if gained <= 0:
        return 0

    if cur_ap < max_ap:
        gained = min(gained, max_ap - cur_ap)
        p["ap"] += gained

    # ✅ 無論 AP 有沒有滿，都推進時間
    p["last_ap_ts"] = (last_dt + step * gained).isoformat()
    return gained
