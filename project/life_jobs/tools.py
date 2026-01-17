# life_jobs/tools.py
# ❗這個檔案「不准」出現任何 discord / commands



# --------------------
# 工具定義
# --------------------

TOOL_DEFS = {
    "採集剪": {"life_job": "採集者", "base_dur": 10},
    "斧頭": {"life_job": "伐木工", "base_dur": 10},
    "十字鎬": {"life_job": "礦工", "base_dur": 10},
    "鋤頭": {"life_job": "農夫", "base_dur": 10},
    "釣竿": {"life_job": "漁夫", "base_dur": 10},
}

# 製作工具需要的材料（⚠️ 只能寫數字）
TOOL_CRAFT_COST = {
    "木材": 1,
    "礦物": 1,
}


# --------------------
# 工具資料操作
# --------------------

def ensure_tools(p: dict) -> dict:
    """確保 p['tools'] 存在"""
    if "tools" not in p or not isinstance(p["tools"], dict):
        p["tools"] = {}
    return p["tools"]


def tool_has(p: dict, tool_name: str) -> bool:
    tools = p.get("tools", {})
    t = tools.get(tool_name)
    if not t:
        return False
    return t.get("cur", 0) > 0


def tool_use_one(p: dict, tool_name: str) -> bool:
    """消耗 1 點工具耐久"""
    tools = ensure_tools(p)
    t = tools.get(tool_name)
    if not t:
        return False

    t["cur"] -= 1
    if t["cur"] <= 0:
        tools.pop(tool_name, None)
    return True


def add_item(inv: dict, item_name: str, qty: int):
    inv[item_name] = inv.get(item_name, 0) + qty
    if inv[item_name] <= 0:
        inv.pop(item_name, None)
