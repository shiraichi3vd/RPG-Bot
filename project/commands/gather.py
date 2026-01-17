import random
from discord.ext import commands
from typing import Optional

from data.data import save_data, fetch_player
from data.map_data import LOCATION_DATA, UNLOCK_ROLES, UNLOCK_RULES, DEST_CHANNELS, ch_link
from gather_engine import (
    require_in_maps,
    has_materials,
    consume_materials,
    auto_battle,
)
from gather_rules import GATHER_RULES
from life_jobs.tools import tool_has, tool_use_one, add_item
from life_jobs.recipes import COOK_RECIPES, BREW_RECIPES, CRAFT_RECIPES
from data.monsters import MONSTERS
from explore_event_engine import pick_explore_event, run_explore_event
from story_event_engine import can_trigger_story_event, run_story_node
from data.story_events import STORY_EVENTS

print("DEBUG require_in_maps from:", require_in_maps.__code__.co_filename)


def spawn_monster(name: str) -> dict:
    base = MONSTERS[name]
    return {
        "name": name,
        **base
    }

class Gather(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # =====================
    # 探索（世界互動入口）
    # TODO: 未來會移至 explore.py
    # =====================
    @commands.command(name="explore", aliases=["探索"])
    async def explore(self, ctx):
        data, p = await fetch_player(ctx)
        if not p:
            return

        # === 取得目前地圖（只允許探索地圖）===
        loc_name = await require_in_maps(
            ctx,
            ["哨所外圍", "中央平原"],
            map_type="explore"
        )
        if not loc_name:
            return


        # =================================================
        # ① 故事事件優先判定（只要命中就直接結束）
        # =================================================
        for event_id, event in STORY_EVENTS.items():
            if can_trigger_story_event(p, event, loc_name):
                print("DEBUG trigger story event =", event_id)
                await run_story_node(ctx, p, event_id, event["start"])
                save_data(data)
                return


        # =================================================
        # ② 一般探索流程
        # =================================================
        loc = LOCATION_DATA[loc_name]

        if p["ap"] < 1:
            return await ctx.send("⚡ 體力不足！")

        # 先扣 AP（探索本身的成本）
        p["ap"] -= 1
        ap_info = f"（⚡ AP -1，剩餘：{p['ap']}/{p.get('max_ap', 10)}）"

        monster_names = loc.get("monsters", [])
        rand = random.random()

        exploration_happened = False  # ⭐ 關鍵旗標

        # === BOSS ===
        if rand < 0.05:
            bosses = [
                n for n in monster_names
                if MONSTERS.get(n, {}).get("is_boss")
            ]
            if bosses:
                mob = spawn_monster(random.choice(bosses))
                win, logs, s_embed = await auto_battle(ctx, p, mob)
                await ctx.send(f"⚠️ **遭遇強敵：{mob['name']}！**{ap_info}")
                if s_embed:
                    await ctx.send(embed=s_embed)
                exploration_happened = True

        # === 探索事件（10%）===
        elif rand < 0.10:
            event = pick_explore_event(loc_name)
            if event:
                await run_explore_event(ctx, p, event)
                exploration_happened = True

        # === 一般戰鬥 ===
        elif rand < 0.4:
            normals = [n for n in monster_names if "(BOSS)" not in n]
            if normals:
                mob = spawn_monster(random.choice(normals))
                win, logs, s_embed = await auto_battle(ctx, p, mob)
                await ctx.send(f"⚔️ **遭遇魔物：{mob['name']}**{ap_info}")
                if s_embed:
                    await ctx.send(embed=s_embed)
                exploration_happened = True

        # === 撿道具 ===
        elif rand < 0.9:
            it, _ = random.choice(loc["items"])
            inv = p.setdefault("inventory", {})
            inv[it] = inv.get(it, 0) + 1
            await ctx.send(f"🌿 找到了 **{it} x1**！{ap_info}")
            exploration_happened = True

        # === 空手 ===
        else:
            await ctx.send(f"🍃 {random.choice(loc['empty_msg'])}{ap_info}")
            exploration_happened = True

        # =================================================
        # ③ 探索後處理（一定會執行）
        # =================================================
        if exploration_happened and loc_name in UNLOCK_RULES:
            p.setdefault("explore_counts", {})
            p.setdefault("unlocks", {})

            p["explore_counts"][loc_name] = p["explore_counts"].get(loc_name, 0) + 1
            rule = UNLOCK_RULES[loc_name]

            if (
                not p["unlocks"].get(rule["unlock"])
                and p["explore_counts"][loc_name] >= rule["need"]
            ):
                p["unlocks"][rule["unlock"]] = True

                # 身分組解鎖
                if ctx.guild and rule["unlock"] in UNLOCK_ROLES:
                    role = ctx.guild.get_role(UNLOCK_ROLES[rule["unlock"]])
                    if role:
                        await ctx.author.add_roles(role)

                # 頻道提示
                if rule["unlock"] in DEST_CHANNELS:
                    await ctx.send(
                        f"🎉 **新地圖已解鎖：{rule['unlock']}！**\n"
                        f"➡️ {ch_link(DEST_CHANNELS[rule['unlock']])}"
                    )

        save_data(data)


    # =====================
    # 廚師 / 藥師 / 工匠
    # =====================
    @commands.command(name="cook", aliases=["廚師", "烹飪", "料理"])
    async def cook(self, ctx, item_name: Optional[str] = None, qty: int = 1):
        await self._craft_common(ctx, "廚師", COOK_RECIPES, item_name, qty)

    @commands.command(name="brew", aliases=["藥師", "製藥", "調藥"])
    async def brew(self, ctx, item_name: Optional[str] = None, qty: int = 1):
        await self._craft_common(ctx, "藥師", BREW_RECIPES, item_name, qty)

    @commands.command(name="craft", aliases=["工匠", "鍛造", "製作"])
    async def craft(self, ctx, item_name: Optional[str] = None, qty: int = 1):
        await self._craft_common(ctx, "工匠", CRAFT_RECIPES, item_name, qty)

    async def _craft_common(self, ctx, life_job, recipes, item_name, qty):
        data, p = await fetch_player(ctx)
        if not p:
            return

        if p.get("life_job") != life_job:
            return await ctx.send(f"你的生活職業不是「{life_job}」。")

        if not item_name:
            return await ctx.send("可製作清單：\n" + "\n".join(f"- {k}" for k in recipes))

        if item_name not in recipes or qty < 1:
            return await ctx.send("無效的物品或數量。")

        recipe = recipes[item_name]
        inv = p.setdefault("inventory", {})
        need = {}

        # 主材料
        for k, v in recipe["need"].items():
            need[k] = need.get(k, 0) + v * qty

        # 燃料 / 容器（例如：空瓶、煤炭）
        fuel = recipe.get("fuel")
        if fuel:
            for k, v in fuel.items():
                need[k] = need.get(k, 0) + v * qty

        if not has_materials(inv, need):
            return await ctx.send("材料不足。")

        consume_materials(inv, need)
        add_item(inv, item_name, qty)

        save_data(data)
        await ctx.send(f"{recipe['msg']}（{item_name} x{qty}）")

    # =====================
    # 採集系
    # =====================
    async def _gather_common(self, ctx, rule_key, success_msg, fail_msg):
        data, p = await fetch_player(ctx)
        if not p:
            return

        rule = GATHER_RULES[rule_key]

        if p.get("life_job") != rule["life_job"]:
            return await ctx.send(rule["msg"]["fail_job"])

        loc_name = await require_in_maps(ctx, rule["maps"])
        if not loc_name:
            return

        if not tool_has(p, rule["tool"]):
            return await ctx.send(rule["msg"]["fail_tool"])

        if p["ap"] < 1:
            return await ctx.send("⚡ 體力不足！")

        p["ap"] -= 1
        ap_text = f"（⚡ AP -1，剩餘：{p['ap']}/{p.get('max_ap', 10)}）"
        tool_use_one(p, rule["tool"])

        rolls = rule["rolls_by_map"].get(loc_name, [])
        r = random.random()
        got, qty = None, 1

        for upper, name, rng in rolls:
            if r <= upper:
                got = name
                qty = random.randint(*rng)
                break

        if not got:
            save_data(data)
            return await ctx.send(fail_msg)

        add_item(p.setdefault("inventory", {}), got, qty)
        save_data(data)
        await ctx.send(f"{success_msg.format(item=got, qty=qty)} {ap_text}")

    @commands.command(name="mine", aliases=["挖礦"])
    async def mine(self, ctx):
        await self._gather_common(ctx, "mine", "⛏️ 你挖到了 **{item}** x{qty}！", "⛏️ 什麼都沒挖到。")

    @commands.command(name="fell", aliases=["伐木", "砍樹"])
    async def fell(self, ctx):
        await self._gather_common(ctx, "fell", "🪓 你獲得了 **{item}** x{qty}！", "🪓 沒有砍到可用木料。")

    @commands.command(name="farm", aliases=["耕作", "種田"])
    async def farm(self, ctx):
        await self._gather_common(ctx, "farm", "🌾 收成了 **{item}** x{qty}！", "🌾 收成不佳。")

    @commands.command(name="fish", aliases=["釣魚"])
    async def fish(self, ctx):
        await self._gather_common(ctx, "fish", "🎣 釣到了 **{item}** x{qty}！", "🎣 魚沒有上鉤。")

    @commands.command(name="herb", aliases=["採集", "採藥"])
    async def herb(self, ctx):
        await self._gather_common(ctx, "herb", "🌿 採集到了 **{item}** x{qty}！", "🌿 沒找到東西。")


async def setup(bot):
    await bot.add_cog(Gather(bot))
