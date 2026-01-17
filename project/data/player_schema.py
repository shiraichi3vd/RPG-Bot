def ensure_player_schema(p: dict) -> dict:
  """
  補齊玩家資料結構（舊角色相容用）
  - 不覆蓋已有資料
  - 只補缺的 key
  """

  # ===== abilities（能力值）=====
  abilities = p.setdefault("abilities", {})
  for k in ["STR", "DEX", "CON", "INT", "WIS", "CHA", "LUK"]:
      abilities.setdefault(k, 0)

  # ===== resources（即時資源）=====
  resources = p.setdefault("resources", {})
  resources.setdefault("hp", p.get("hp", 0))
  resources.setdefault("mp", p.get("mp", 0))
  resources.setdefault("ap", p.get("ap", p.get("max_ap", 10)))

  # ===== limits（上限）=====
  limits = p.setdefault("limits", {})
  limits.setdefault("max_hp", p.get("max_hp", resources["hp"]))
  limits.setdefault("max_mp", p.get("max_mp", resources["mp"]))
  limits.setdefault("max_ap", p.get("max_ap", 10))

  # ===== combat（戰鬥派生值）=====
  combat = p.setdefault("combat", {})
  for k in ["ATK", "DEF", "HIT", "EVA", "CRI"]:
      combat.setdefault(k, 0)

  # ===== 探索相關（防止 KeyError）=====
  p.setdefault("explore_count", 0)
  p.setdefault("explore_counts", {})
  p.setdefault("unlocks", {})

  p.setdefault("inventory", {})
  p.setdefault("tools", {})
  p.setdefault("gold", 0)

  # ⭐ 新增這個
  p.setdefault("clues", {})

  # 如果你之後要用
  p.setdefault("event_flags", {})
  p.setdefault("quests", {})

  return p
