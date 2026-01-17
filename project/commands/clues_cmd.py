import discord
from discord.ext import commands

from data.data import fetch_player, save_data
from story_event_engine import run_story_node, can_trigger_story_event
from data.map_data import LOCATION_DATA
from data.story_events import STORY_EVENTS

class Clues(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="clues", aliases=["線索"])
    async def clues(self, ctx, *, clue_name: str | None = None):
        data, p = await fetch_player(ctx)
        if not p:
            return

        clues = p.get("clues", {})
        if not clues:
            return await ctx.send("🧩 你目前還沒有獲得任何線索。")

        # =========================
        # 1️⃣ !clues → 列出線索
        # =========================
        if not clue_name:
            embed = discord.Embed(
                title="🧩 已獲得的線索",
                color=0x3498db
            )

            for cid, info in clues.items():
                text = "\n".join(info.get("notes", [])) or "（尚無詳細記錄）"

                if info.get("event"):
                    text += "\n➡️ 可追查事件：使用 `!clues 線索名稱`"

                embed.add_field(
                    name=cid,
                    value=text,
                    inline=False
                )

            await ctx.send(embed=embed)
            return

        # =========================
        # 2️⃣ !clues 線索名稱 → 開事件
        # =========================
        clue_name = clue_name.strip()

        if clue_name not in clues:
            return await ctx.send("❌ 找不到這條線索。")

        info = clues[clue_name]
        event_id = info.get("event")
        if not event_id:
            return await ctx.send("這條線索目前沒有可追查的事件。")

        # 地圖限制（由事件本身決定）
        event = run_story_node.__globals__["STORY_EVENTS"].get(event_id)
        limit_maps = event.get("maps") if event else None
        if limit_maps:
            loc = p.get("location")
            if loc not in limit_maps:
                return await ctx.send(f"📍 這條線索只能在【{'、'.join(limit_maps)}】追查。")

        # 啟動故事事件
        event = STORY_EVENTS[event_id]
        if not can_trigger_story_event(p, event):
            return await ctx.send("📍 這條線索目前無法在這裡追查。")

        await run_story_node(ctx, p, event_id, event["start"])

        save_data(data)


# ⭐⭐⭐ 關鍵：Extension 入口 ⭐⭐⭐
async def setup(bot):
    await bot.add_cog(Clues(bot))
