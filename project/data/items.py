ITEMS = {
    # ===== 藥店｜樹脂之櫃 =====
    "藥草": {
        "type": "consume",
        "hp_flat": 10,
        "desc": "基礎草藥，能止住小傷。"
    },
    "應急藥水": {
        "type": "consume",
        "hp_pct": 0.20,
        "desc": "快速處理傷勢的藥劑。"
    },
    "治療藥水": {
        "type": "consume",
        "hp_pct": 0.50,
        "desc": "高級藥劑，能有效治療重傷。"
    },
    "樹脂醒神露": {
        "type": "consume",
        "mp_pct": 0.15,
        "desc": "以樹脂調製，能提振精神。"
    },
    "松針秘釀": {
        "type": "consume",
        "mp_pct": 0.35,
        "desc": "氣味強烈的藥劑，能迅速恢復魔力。"
    },

    # ===== 食物店｜薪火食堂 =====
    "黑麵包": {
        "type": "consume",
        "ap": 2,
        "desc": "咬起來很硬，但能填飽肚子。"
    },
    "特製肉乾": {
        "type": "consume",
        "ap": 5,
        "desc": "歐森老闆推薦的美味。"
    },
    "薪火燉肉": {
        "type": "consume",
        "hp_pct": 0.10,
        "mp_pct": 0.10,
        "ap": 2,
        "desc": "熱騰騰的燉肉，讓人重新振作。"
    },

    # ===== 雜貨鋪｜巡道補給 =====
    "乾糧組": {
        "type": "consume",
        "ap": 3,
        "desc": "簡單的乾糧，適合路上食用。"
    },
    "補給包": {
        "type": "consume",
        "ap": 7,
        "desc": "適合長途探索使用。"
    },
    "簡易帳篷": {
        "type": "camp",
        "ap": 4,
        "desc": "可在探索區短暫休息用。"
    }
}


ITEM_CATEGORY = {
    # ===== 材料 =====
    "藥草": "材料",
    "蜂蜜": "材料",
    "樹脂": "材料",
    "楓木": "材料",
    "桃木": "材料",
    "柳木": "材料",
    "銅礦": "材料",
    "鐵礦": "材料",
    "煤炭": "材料",
    "金礦": "材料",
    "鑽石礦": "材料",
    "小麥": "材料",
    "野菜": "材料",
    "稻米": "材料",
    "鹽巴": "材料",
    "鯽魚": "材料",
    "鱸魚": "材料",
    "石頭": "材料",
    "生雞肉": "材料",
    "羽毛": "材料",
    "果實": "材料",
    "生豬肉": "材料",
    "豬皮": "材料",
    "生牛肉": "材料",
    "牛皮": "材料",
    "野生肉": "材料",
    "狼牙": "材料",
    "狼皮": "材料",
    "獸骨": "材料",
    "蜥蜴皮": "材料",
    "巨獸之皮": "材料",
    "粗獸骨": "材料",

    # ===== 恢復道具 =====
    "黑麵包": "恢復",
    "特製肉乾": "恢復",
    "補給包": "恢復",
    "薪火燉肉": "恢復",
    "應急藥水": "恢復",
    "治療藥水": "恢復",
    "樹脂醒神露": "恢復",
    "松針秘釀": "恢復",
    "乾糧組": "恢復",

    # ===== 探索道具 =====
    "簡易帳篷": "探索道具",

    # ===== 雜物 =====
    "破布": "雜物",
    "斷牙": "雜物",
    "破舊護符": "雜物",
    "空瓶": "雜物",
    "裂角": "雜物",
    "古舊護符": "雜物",
    "硬化鱗片": "雜物",
    "腐化黏液": "雜物",
    "破碎甲片": "雜物",
    "銳爪": "雜物",
    "樹枝": "雜物",
    "銅錢袋": "雜物",
}

CAT_EMOJI = {
    "材料": "🪵",
    "恢復": "🧪",
    "探索道具": "🧭",
    "裝備": "🗡️",
    "工具": "🧰",
    "雜物": "📦", 
}


ITEM_TAGS = {
    # ===== 木材 =====
    "桃木": ["木材", "低階"],
    "楓木": ["木材", "低階"],
    "柳木": ["木材", "高階"],

    # ===== 礦物 =====
    "石頭": ["礦物", "低階"],
    "煤礦": ["燃料", "低階"],
    "銅礦": ["礦物", "低階"],
    "鐵礦": ["礦物", "中階"],
    "金礦": ["礦物", "高階"],
    "鑽石礦": ["礦物", "高階"],

    # ===== 農作物 =====
    "小麥": ["漁獲", "低階"],
    "野菜": ["漁獲", "低階"],
    "稻米": ["漁獲", "中階"],

    # ===== 草藥 =====
    "藥草": ["草藥", "低階"],
    "蜂蜜": ["草藥", "低階"],
    "樹脂": ["草藥", "中階"],

    # ===== 漁獲 =====
    "鹽巴": ["漁獲", "低階"],
    "鯽魚": ["漁獲", "低階"],
    "鱸魚": ["漁獲", "中階"],
}

MATERIAL_TIER = {
    # ===== 木材 =====
    "桃木": 2,
    "楓木": 6,
    "柳木": 10,

    # ===== 礦物 =====
    "石頭": 2,
    "銅礦": 6,
    "鐵礦": 10,
    "金礦": 14,
    "鑽石礦": 30,
}

# === 工具製作用的材料判斷 ===


def is_tool_wood(item_name: str) -> bool:
    """
    是否可用作工具的木材
    """
    tags = ITEM_TAGS.get(item_name, [])
    return "木材" in tags


def is_tool_ore(item_name: str) -> bool:
    """
    是否可用作工具的礦物（不含燃料）
    """
    tags = ITEM_TAGS.get(item_name, [])
    return "礦物" in tags


def apply_item_effect(p: dict, item_name: str):
    """
    套用 ITEMS 裡的效果到玩家 p
    支援：hp_flat / hp_pct / mp_pct / ap
    回傳 (hp_delta, mp_delta, ap_delta)
    """
    eff = ITEMS.get(item_name, {})
    hp0, mp0, ap0 = p["hp"], p["mp"], p["ap"]

    # HP 固定
    if "hp_flat" in eff:
        p["hp"] = min(p["max_hp"], p["hp"] + int(eff["hp_flat"]))

    # HP 百分比（四捨五入）
    if "hp_pct" in eff:
        heal = int(round(p["max_hp"] * float(eff["hp_pct"])))
        p["hp"] = min(p["max_hp"], p["hp"] + heal)

    # MP 百分比（四捨五入）
    if "mp_pct" in eff:
        heal = int(round(p["max_mp"] * float(eff["mp_pct"])))
        p["mp"] = min(p["max_mp"], p["mp"] + heal)

    # AP 固定
    if "ap" in eff:
        p["ap"] = min(p.get("max_ap", 10), p["ap"] + int(eff["ap"]))

    return (p["hp"] - hp0, p["mp"] - mp0, p["ap"] - ap0)


def format_item_effect(item_name: str) -> str:
    eff = ITEMS.get(item_name, {})
    parts = []
    if "hp_flat" in eff:
        parts.append(f"HP +{eff['hp_flat']}")
    if "hp_pct" in eff:
        parts.append(f"HP +{int(eff['hp_pct']*100)}%")
    if "mp_pct" in eff:
        parts.append(f"MP +{int(eff['mp_pct']*100)}%")
    if "ap" in eff:
        parts.append(f"AP +{eff['ap']}")
    return " / ".join(parts) if parts else "—"
