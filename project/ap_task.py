import datetime as dt

from ap_utils import sync_ap
from discord.ext import tasks
from data.data import load_data, save_data

# ✅ 改成：每 1 分鐘跑一次，但用 sync_ap(p) 計算「離線期間應補多少」
@tasks.loop(minutes=1)
async def ap_recovery():
    data = load_data()
    dirty = False

    for p in data.values():
        gained = sync_ap(p)
        if gained >= 0:
            dirty = True

    if dirty:
        save_data(data)
