import json
import os
import datetime as dt

from data.items import ITEM_CATEGORY 
from data.player_schema import ensure_player_schema

DATA_FILE = "players.json"

# --- 等級 / 經驗系統（全域）---
LEVEL_CAP = 20  # 之後要 50 就改這裡
BASE_EXP = 100
EXP_GROWTH = 1.6


def load_data():
    if not os.path.exists(DATA_FILE):
        return {}

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return {}

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def chunk_list(lst, size):
    """把 list 切成每 size 個一組"""
    return [lst[i:i + size] for i in range(0, len(lst), size)]

def classify_inventory(p):
    """
    依 ITEM_CATEGORY 分類 inventory 內容
    """
    inv = p.get("inventory", {})
    tools = p.get("tools", {})   # 工具耐久
    gold = p.get("gold", 0)

    mats, consumes, equips, others = [], [], [], []
    tool_lines = []

    # ===== 工具（耐久）=====
    # tools 結構： {"斧頭": {"cur": 24, "max": 26}}
    for tool_name, dur in tools.items():
        cur = dur.get("cur", 0)
        max_ = dur.get("max", 0)
        tool_lines.append(f"🧰 **{tool_name}** ({cur}/{max_})")

    # ===== 道具分類 =====
    for item, qty in inv.items():
        if qty <= 0:
            continue

        category = ITEM_CATEGORY.get(item)

        # 材料
        if category == "材料":
            mats.append(f"• {item} ×{qty}")
            continue

        # 恢復道具
        if category == "恢復":
            consumes.append(f"• {item} ×{qty}")
            continue

        # 探索 / 裝備
        if category in ("探索道具", "裝備"):
            equips.append(f"• {item} ×{qty}")
            continue

        # 其他（沒有分類到的一律進這）
        others.append(f"• {item} ×{qty}")

    return gold, mats, consumes, equips, tool_lines, others


def now_utc() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def parse_dt_utc(s: str | None) -> dt.datetime | None:
    if not s:
        return None
    d = dt.datetime.fromisoformat(s)
    if d.tzinfo is None:
        d = d.replace(tzinfo=dt.timezone.utc)
    return d.astimezone(dt.timezone.utc)


async def fetch_player(ctx):
    data = load_data()
    p = data.get(str(ctx.author.id))

    if not p:
        await ctx.send("❌ 找不到角色資料，請先創建角色。")
        return data, None

    # ⭐ 關鍵：永遠在這裡補 schema
    ensure_player_schema(p)

    return data, p

