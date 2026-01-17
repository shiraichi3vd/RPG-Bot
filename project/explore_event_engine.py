# explore_event_engine.py
import random
import discord

from data.explore_events import EXPLORE_EVENTS
from data.clues import add_clue

class ExploreEventView(discord.ui.View):
    def __init__(self, p: dict, event: dict):
        super().__init__(timeout=60)
        self.p = p
        self.event = event
        self.resolved = False
        # ⭐⭐⭐ 關鍵：從事件資料讀按鈕文字 ⭐⭐⭐
        buttons = event.get("buttons", {})
        self.inspect.label = buttons.get("inspect", "查看")
        self.leave.label = buttons.get("leave", "離開")

    # 👀 查看
    @discord.ui.button(label="查看", style=discord.ButtonStyle.primary)
    async def inspect(self, interaction: discord.Interaction, button: discord.ui.Button):
        if self.resolved:
            return

        self.resolved = True
        await interaction.response.defer()

        stat = self.event["check"]["stat"]
        dc = self.event["check"]["dc"]

        stat_val = self.p["abilities"].get(stat, 0)
        roll = random.randint(1, 20)
        total = roll + stat_val
        success = total >= dc

        embed = discord.Embed(
            title=f"🌿 {self.event['title']}",
            color=0x2ecc71 if success else 0xe74c3c
        )

        embed.add_field(
            name="判定",
            value=f"{stat} 擲骰：{roll} + {stat_val} = **{total}**（DC {dc}）",
            inline=False
        )

        if success:
            res = self.event["success"]
            embed.add_field(name="結果（成功）", value=res["text"], inline=False)
            
            if "clue" in res:
                add_clue(
                    self.p,
                    res["clue"]["id"],
                    res["clue"]["note"]
                )

            for item, qty in res.get("items", {}).items():
                self.p["inventory"][item] = self.p["inventory"].get(item, 0) + qty

    


            for item, qty in res.get("items", {}).items():
                self.p["inventory"][item] = self.p["inventory"].get(item, 0) + qty

        else:
            res = self.event["fail"]
            embed.add_field(name="結果（失敗）", value=res["text"], inline=False)

            if "hp" in res:
                self.p["resources"]["hp"] = max(
                    1,
                    self.p["resources"]["hp"] + res["hp"]
                )

        self.clear_items()
        await interaction.edit_original_response(embed=embed, view=self)

    # 🚶 離開
    @discord.ui.button(label="離開", style=discord.ButtonStyle.secondary)
    async def leave(self, interaction: discord.Interaction, button: discord.ui.Button):
        if self.resolved:
            return

        self.resolved = True
        await interaction.response.defer()

        embed = discord.Embed(
            title=f"🌿 {self.event['title']}",
            description=self.event["leave"]["text"],
            color=0x95a5a6
        )

        self.clear_items()
        await interaction.edit_original_response(embed=embed, view=self)


def pick_explore_event(location: str):
    events = EXPLORE_EVENTS.get(location, [])
    if not events:
        return None
    return random.choice(events)


async def run_explore_event(ctx, p: dict, event: dict):
    # === 一次性事件判定（例如草叢痕跡 → 盜賊藏匿處）===
    after = event.get("after_complete")
    if after:
        flag = after.get("flag")
        if p.get("story_flags", {}).get(flag):
            embed = discord.Embed(
                title=f"🌿 {event['title']}",
                description=after.get("desc", ""),
                color=0x7f8c8d
            )
            await ctx.send(embed=embed)
            return



    embed = discord.Embed(
        title=f"🌿 {event['title']}",
        description=event["desc"],
        color=0x95a5a6
    )

    view = ExploreEventView(p, event)
    await ctx.send(embed=embed, view=view)
