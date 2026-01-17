import discord
import random
import datetime as dt

from data.map_data import DEST_CHANNELS
from life_jobs.life_jobs import LIFE_JOBS
from data.items import apply_item_effect
from life_jobs.tools import add_item
from data.data import BASE_EXP, EXP_GROWTH
from data.growth_data import GROWTH_DATA
from data.combat_calc import recalc_combat
from data.map_data import LOCATION_DATA


def roll_from_table(table):
  r = random.random()
  for threshold, item, qty_range in table:
    if r <= threshold:
      if not item:
        return None, 0
      lo, hi = qty_range
      return item, random.randint(lo, hi)
  return None, 0

def exp_to_next(level: int) -> int:
  """從 level 升到 level+1 需要的 EXP"""
  return int(round(BASE_EXP * (EXP_GROWTH ** (level - 1))))

def run_gather(*, player, rule, location, use_tool_fn):
  # 生活職業檢查
  if player.get("life_job") != rule["life_job"]:
    return {
        "ok": False,
        "error": rule["msg"]["fail_job"],
        "used_tool": False,
        "items": {},
    }

  # 工具檢查
  tool_name = rule.get("tool")
  if tool_name:
    if not use_tool_fn(player, tool_name, dry_run=True):
      return {
          "ok": False,
          "error": rule["msg"]["fail_tool"],
          "used_tool": False,
          "items": {},
      }

  # 掉落表
  table = rule["rolls_by_map"].get(location)
  if not table:
    return {
        "ok": False,
        "error": "這個地點無法進行此採集。",
        "used_tool": False,
        "items": {},
    }

  item, qty = roll_from_table(table)

  gained = {}
  if item and qty > 0:
    gained[item] = qty

  # 真正消耗工具
  if tool_name:
    use_tool_fn(player, tool_name, dry_run=False)

  return {
      "ok": True,
      "error": None,
      "used_tool": bool(tool_name),
      "items": gained,
  }


def get_map_from_channel(channel_id: int, dest_channels: dict) -> str | None:
    for map_name, ch_id in dest_channels.items():
        if channel_id == ch_id:
            return map_name
    return None



def need_tool_for_life_job(life_job: str) -> str | None:
  info = LIFE_JOBS.get(life_job)
  return info["tool"] if info else None


async def require_in_maps(ctx, allowed_maps: list[str], *, map_type: str | None = None):
    loc_name = get_map_from_channel(ctx.channel.id, DEST_CHANNELS)
    if not loc_name:
        await ctx.send("🌍 這個頻道不是地圖頻道。")
        return None

    if loc_name not in allowed_maps:
        await ctx.send(
            f"⛔ 這裡不能使用該指令。\n"
            f"請前往：**{' / '.join(allowed_maps)}**"
        )
        return None

    if map_type:
        loc = LOCATION_DATA.get(loc_name)
        if not loc or loc.get("type") != map_type:
            await ctx.send(f"⛔ 這裡不是可用的{map_type}地區。")
            return None

    return loc_name


def grant_exp(p: dict, gained: int) -> list[tuple[dict, dict]]:
  """
  回傳 [(before, after), ...]
  """
  level_ups: list[tuple[dict, dict]] = []

  gained = max(0, int(gained))
  p["exp"] = p.get("exp", 0) + gained

  while p["exp"] >= p["max_exp"]:
      before = snapshot_player(p)

      apply_level_up(p)  # ⚠️ 這裡會提升 level / stats / hp / mp

      after = snapshot_player(p)
      level_ups.append((before, after))

      p["max_exp"] = exp_to_next(p["level"])

  return level_ups



def apply_level_up(p: dict) -> str:
    job = p["job"]
    g = GROWTH_DATA[job]

    # ===== 1️⃣ 等級提升 =====
    p["level"] += 1

    abilities = p["abilities"]

    # ===== 2️⃣ 主屬性：每級 +1 =====
    pri = g["pri"]
    abilities[pri] = abilities.get(pri, 0) + 1

    # ===== 3️⃣ 副屬性：每 2 級 +1 =====
    if p["level"] % 2 == 0:
        sec = g["sec"]
        abilities[sec] = abilities.get(sec, 0) + 1

    # ===== 4️⃣ HP / MP 上限成長（比例）=====
    limits = p["limits"]
    resources = p["resources"]

    limits["max_hp"] = max(1, int(round(limits["max_hp"] * (1 + g["hp"]))))
    limits["max_mp"] = max(0, int(round(limits["max_mp"] * (1 + g["mp"]))))

    # 升級回滿
    resources["hp"] = limits["max_hp"]
    resources["mp"] = limits["max_mp"]

    # ===== 5️⃣ 最後才重算戰鬥數值（只一次）=====
    recalc_combat(p)

    # ===== 6️⃣ 回傳升級訊息 =====
    msg = f"⬆️ 升級！現在 Lv.{p['level']}（{pri}+1"
    if p["level"] % 2 == 0:
        msg += f"，{g['sec']}+1"
    msg += "）"

    return msg


def snapshot_player(p: dict) -> dict:
  """
  擷取升級前/後用的玩家快照
  （只保留 embed 需要的資料）
  """
  return {
      "level": p.get("level", 1),
      "exp": p.get("exp", 0),
      "max_exp": p.get("max_exp", 0),
      "hp": p.get("hp", 0),
      "max_hp": p.get("max_hp", 0),
      "mp": p.get("mp", 0),
      "max_mp": p.get("max_mp", 0),
      "stats": p.get("stats", {}).copy(),  # STR / CON / INT / DEX / LUK
  }

def build_level_up_embed(p, before: dict, after: dict):
  embed = discord.Embed(
      title=f"🎉 等級提升！Lv.{before['level']} → Lv.{after['level']}",
      color=0xf1c40f
  )

  # ===== 左欄：目前狀態 =====
  embed.add_field(
      name="目前狀態",
      value=(
          f"⭐ 等級：Lv.{after['level']}\n"
          f"📈 EXP：{after['exp']} / {after['max_exp']}\n"
          f"❤️ HP：{after['hp']} / {after['max_hp']}\n"
          f"💙 MP：{after['mp']} / {after['max_mp']}"
      ),
      inline=True
  )

  # ===== 右欄：基礎屬性 =====
  stat_lines = []
  for k in ["STR", "CON", "INT", "DEX", "LUK"]:
      b = before["stats"][k]
      a = after["stats"][k]
      if a > b:
          stat_lines.append(f"**{k}：{b} → {a}**")
      else:
          stat_lines.append(f"{k}：{b}")

  embed.add_field(
      name="基礎屬性",
      value="\n".join(stat_lines),
      inline=True
  )

  # ===== 成長（HP / MP）=====
  grow_lines = []
  if after["max_hp"] > before["max_hp"]:
      grow_lines.append(f"❤️ HP：{before['max_hp']} → **{after['max_hp']}**")
  if after["max_mp"] > before["max_mp"]:
      grow_lines.append(f"💙 MP：{before['max_mp']} → **{after['max_mp']}**")

  if grow_lines:
      embed.add_field(
          name="成長",
          value="\n".join(grow_lines),
          inline=False
      )

  embed.set_footer(text="持續冒險，變得更強吧！")

  return embed



def calc_mob_exp(mob: dict) -> int:
  lv = mob.get("lv", 1)
  hp = mob.get("hp", 10)
  return int(round(20 + lv * 8 + hp / 10))


def has_materials(inv: dict, need: dict) -> bool:
  for k, v in need.items():
    if inv.get(k, 0) < v:
      return False
  return True


def consume_materials(inv: dict, need: dict):
  for k, v in need.items():
    add_item(inv, k, -v)


def now_utc():
  return dt.datetime.now(dt.timezone.utc)


# --- 4. 戰鬥引擎 ---

async def auto_battle(ctx, p, mob):
  logs = [f"⚔️ **戰鬥開始：{p['name']} vs {mob['name']} (Lv.{mob['lv']})**"]
  p_hp = p["hp"]
  m_hp = mob["hp"]
  p_mp = p["mp"]
  cd = 0
  # 聖騎士：本場戰鬥用的一次性護盾（減傷%）
  shield_pct = 0.0

  # 簡易基礎攻擊力計算
  base_atk = p["stats"].get("STR", 5) + p["stats"].get("DEX", 5)

  while p_hp > 0 and m_hp > 0:
    # --- 同步 p_hp/p_mp 回玩家物件，讓道具套用好做 ---
    p["hp"] = p_hp
    p["mp"] = p_mp

    # === 玩家回合：自動補血（吃 ITEMS 的 %/flat）===
    if p_hp < p["max_hp"] * 0.3:
      for medicine in ["治療藥水", "應急藥水", "藥草"]:
        if p["inventory"].get(medicine, 0) > 0:
          hp_d, mp_d, ap_d = apply_item_effect(p, medicine)

          p["inventory"][medicine] -= 1
          if p["inventory"][medicine] <= 0:
            p["inventory"].pop(medicine, None)

          # 更新本地變數
          p_hp, p_mp = p["hp"], p["mp"]
          logs.append(f"🧪 自動使用 **{medicine}**，恢復 HP {hp_d}" +
                      (f"，MP {mp_d}" if mp_d else "") + "！")
          break

    # === 玩家回合：決定技能 or 普攻 ===
    used_skill = False
    dmg = 0
    ignore_def_pct = 0.0  # 遊俠用：部分無視防禦

    # 這裡保留你原本的 base_atk
    dmg = base_atk

    if cd == 0:
      # 戰士：重擊（高倍率）
      if p["job"] == "戰士" and p_mp >= 5:
        dmg = int(base_atk * 1.5)
        p_mp -= 5
        cd = 3
        used_skill = True
        logs.append(f"💥 施放 [重擊] 造成 {dmg} 傷害！")

      # 聖騎士：神聖打擊（傷害略低 + 下一次被打減傷）
      elif p["job"] == "聖騎士" and p_mp >= 8:
        dmg = int(base_atk * 1.2)
        p_mp -= 8
        cd = 3
        used_skill = True

        shield_pct = 0.25  # ✅ 下一次怪物打你時，減傷 25%
        logs.append(f"🛡️ 施放 [神聖打擊] 造成 {dmg} 傷害，並獲得護盾（下次受傷 -25%）！")

      # 遊蕩者：致命一擊（高倍率 + 20% 翻倍）
      elif p["job"] == "遊蕩者" and p_mp >= 6:
        dmg = int(base_atk * 1.7)
        if random.random() < 0.2:
          dmg *= 2
          logs.append("⚡ 觸發致命一擊！")
        p_mp -= 6
        cd = 4
        used_skill = True
        logs.append(f"🗡️ 施放 [致命一擊] 造成 {dmg} 傷害！")

      # 法師：法術（吃 INT，讓法師真的像法師）
      elif p["job"] == "法師" and p_mp >= 6:
        int_stat = p["stats"].get("INT", 5)
        dmg = int(base_atk * 1.2 + int_stat * 1.5)
        p_mp -= 6
        cd = 3
        used_skill = True
        logs.append(f"✨ 施放 [火球術] 造成 {dmg} 傷害！")

      # 遊俠：精準射擊（中倍率 + 部分無視防禦）
      elif p["job"] == "遊俠" and p_mp >= 6:
        dmg = int(base_atk * 1.35)
        ignore_def_pct = 0.5  # ✅ 無視對方 50% 防禦
        p_mp -= 6
        cd = 3
        used_skill = True
        logs.append(f"🏹 施放 [精準射擊] 造成 {dmg} 傷害（無視 50% 防禦）！")

    # === 結算傷害（技能與普攻共用）===
    eff_def = mob["def"]
    if ignore_def_pct > 0:
      eff_def = int(mob["def"] * (1 - ignore_def_pct))

    real_dmg = max(1, dmg - eff_def)
    m_hp -= real_dmg

    if not used_skill:
      logs.append(f"🗡️ 普通攻擊造成 {real_dmg} 傷害！")

    if m_hp <= 0:
      break

    # === 怪物回合 ===
    p_dmg = max(1, mob["atk"] - (p["stats"].get("CON", 5) // 2))

    # ✅ 聖騎士護盾：只吃一次，吃完歸零
    if shield_pct > 0:
      reduced = max(1, int(p_dmg * (1 - shield_pct)))
      logs.append(f"🛡️ 護盾吸收傷害！你受到 {reduced} 傷害（原本 {p_dmg}）")
      p_dmg = reduced
      shield_pct = 0.0

    p_hp -= p_dmg

    # === 每回合結束 CD 遞減 ===
    if cd > 0:
      cd -= 1

  # === while 結束後：把結果寫回玩家 ===
  p["hp"] = p_hp
  p["mp"] = p_mp

  if p_hp <= 0:
    p["hp"] = 1  # 保留一命
    return False, logs + ["💀 你被打倒了，好心的路人救了你一命。"], None

  # === 掉落判定（戰鬥結束才做）===
  received = []
  for item, chance in mob["drops"].items():
      if random.randint(1, 100) <= chance:
          p["inventory"][item] = p["inventory"].get(item, 0) + 1
          received.append(item)

  gold_drop = random.randint(*mob["gp_range"])
  p["gold"] += gold_drop

  exp_gain = calc_mob_exp(mob)

  # ⭐ 升級判定（只拿 before / after）
  level_up_infos = grant_exp(p, exp_gain)
  before, after = (level_up_infos[-1] if level_up_infos else (None, None))

  # =========================
  # ⭐ 唯一戰鬥結束 embed
  # =========================
  embed = discord.Embed(
      title="⚔️ 戰鬥結束",
      color=0xf1c40f if before else 0x2ecc71
  )

  # ── 第一排：對手 / 獎勵 ─────────────────
  embed.add_field(
      name="對手",
      value=f"{mob['name']} (Lv.{mob['lv']})",
      inline=True
  )

  drop_text = "、".join(received) if received else "無"
  embed.add_field(
      name="獎勵",
      value=f"🪙 +{gold_drop} GP\n🎁 {drop_text}",
      inline=True
  )

  # Spacer（強制換排）
  embed.add_field(name="\u200b", value="\u200b", inline=True)

  # ── 第二排左：目前狀態 ─────────────────
  embed.add_field(
      name="目前狀態",
      value=(
          f"⭐ 等級：Lv.{p['level']}\n"
          f"📈 EXP：{p['exp']}/{p['max_exp']}\n"
          f"❤️ HP：{p['hp']}/{p['max_hp']}\n"
          f"💙 MP：{p['mp']}/{p['max_mp']}"
      ),
      inline=True
  )

  # ── 第二排右：基礎屬性 ─────────────────
  stat_lines = []
  for k in ["STR", "CON", "INT", "DEX", "LUK"]:
      if before and after and after["stats"][k] > before["stats"][k]:
          stat_lines.append(f"{k}：{before['stats'][k]} → {after['stats'][k]}")
      else:
          stat_lines.append(f"{k}：{p['stats'][k]}")

  embed.add_field(
      name="基礎屬性",
      value="\n".join(stat_lines),
      inline=True
  )

  # =========================
  # ⭐ 上方文字（只一行）
  # =========================
  content = (
      f"🎉 勝利！恭喜等級提升至 Lv.{p['level']}！"
      if before
      else f"🏆 勝利！獲得 EXP：{exp_gain}"
  )

  return True, [content], embed



  



def build_post_battle_embed(p, mob_name: str, gold_gain: int,
                            drops: list[str]) -> discord.Embed:
  embed = discord.Embed(title="⚔️ 戰鬥結束", color=0x2ecc71)
  embed.add_field(name="對手", value=mob_name, inline=True)
  embed.add_field(
      name="獎勵",
      value=f"🪙 +{gold_gain} GP\n🎁 {', '.join(drops) if drops else '無'}",
      inline=True)
  embed.add_field(
      name="目前狀態",
      value=
      (f"❤️ {p['hp']}/{p['max_hp']}  "
       f"💙 {p['mp']}/{p['max_mp']}  "
       f"⚡ {p['ap']}/{p.get('max_ap', 10)}\n"
       f"⭐ Lv.{p.get('level',1)}  EXP {p.get('exp',0)}/{p.get('max_exp',100)}"
       ),
      inline=False)
  return embed
