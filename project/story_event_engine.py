import discord
import random

from data.story_events import STORY_EVENTS
from data.data import save_data, load_data


def can_trigger_story_event(p: dict, event: dict, loc_name: str) -> bool:
    trigger = event["trigger"]

    if trigger.get("completed"):
        return False

    if p["resources"]["ap"] < trigger.get("ap", 0):
        return False

    need_clue = trigger.get("clue")
    if need_clue and need_clue not in p.get("clues", {}):
        return False

    maps = trigger.get("maps")
    if maps and loc_name not in maps:
        return False

    return True


class StoryEventView(discord.ui.View):
    def __init__(self, p: dict, event_id: str, node_id: str):
        super().__init__(timeout=120)
        self.p = p
        self.event_id = event_id
        self.node_id = node_id
        self.event = STORY_EVENTS[event_id]

        node = self.event["nodes"][node_id]

        for key, opt in node.get("options", {}).items():

            # 職業限制
            job_only = opt.get("job_only")
            if job_only and p.get("job") not in job_only:
                continue

            self.add_item(StoryOptionButton(key, opt, self))


class StoryOptionButton(discord.ui.Button):
    def __init__(self, key: str, opt: dict, view: "StoryEventView"):
        super().__init__(
            label=opt.get("text", key),
            style=discord.ButtonStyle.primary
        )
        self.opt = opt
        self.view_ref = view

    async def callback(self, interaction: discord.Interaction):
        await interaction.response.defer()

        p = self.view_ref.p
        event = self.view_ref.event
        event_id = self.view_ref.event_id
        node_id = self.view_ref.node_id
        opt = self.opt

        # 已完成就不再處理
        if p.get("story_flags", {}).get(event_id):
            await interaction.followup.send(
                "你已經處理過這件事，這裡沒有新的線索。",
                ephemeral=True
            )
            return

        data = load_data()

        # =====================
        # 1️⃣ AP 消耗
        # =====================
        ap_cost = opt.get("ap", 0)
        if ap_cost:
            p["resources"]["ap"] = max(0, p["resources"]["ap"] - ap_cost)

        embed = discord.Embed(
            title=f"📜 {event['title']}",
            color=0x3498db
        )

        # =====================
        # 2️⃣ 判定（若有）
        # =====================
        success = True
        check = opt.get("check")

        if check:
            stat = check["stat"]
            dc = check["dc"]

            stat_val = p["abilities"].get(stat, 0)
            roll = random.randint(1, 20)
            total = roll + stat_val
            success = total >= dc

            embed.add_field(
                name="判定結果",
                value=f"{stat} 擲骰：{roll} + {stat_val} = **{total}**（DC {dc}）",
                inline=False
            )

        # =====================
        # 3️⃣ 結果
        # =====================
        result = opt.get("success") if success else opt.get("fail")

        if result:
            embed.add_field(
                name="結果",
                value=result.get("text", ""),
                inline=False
            )

            # HP / AP
            if "hp" in result:
                p["resources"]["hp"] = max(
                    1,
                    p["resources"]["hp"] + result["hp"]
                )
            if "ap" in result:
                p["resources"]["ap"] = max(
                    0,
                    p["resources"]["ap"] + result["ap"]
                )

            # 金錢
            if "gold" in result:
                p["gold"] = p.get("gold", 0) + result["gold"]

            # 物品
            for item, qty in result.get("items", {}).items():
                inv = p.setdefault("inventory", {})
                inv[item] = inv.get(item, 0) + qty

            # 線索（結構一致）
            for cid in result.get("clues", []):
                p.setdefault("clues", {})
                p["clues"].setdefault(cid, {"level": 1, "notes": []})

        # =====================
        # 4️⃣ 完成 / 跳轉
        # =====================
        if opt.get("complete"):
            p.setdefault("story_flags", {})
            p["story_flags"][event_id] = True
            embed.set_footer(text="（事件完成）")
            await interaction.edit_original_response(embed=embed, view=None)

        elif opt.get("next"):
            new_view = StoryEventView(p, event_id, opt["next"])
            await interaction.edit_original_response(embed=embed, view=new_view)

        else:
            embed.set_footer(text="（事件結束）")
            self.view_ref.clear_items()
            await interaction.edit_original_response(embed=embed, view=self.view_ref)

        data[str(interaction.user.id)] = p
        save_data(data)


async def run_story_node(interaction, p, event_id: str, node_id: str):
    event = STORY_EVENTS[event_id]
    node = event["nodes"][node_id]

    embed = discord.Embed(
        title=event["title"],
        description=node["text"],
        color=0x8e44ad
    )

    view = StoryEventView(p, event_id, node_id)
    await interaction.edit_original_response(embed=embed, view=view)


async def run_story_event(ctx, p: dict, event_id: str):
    event = STORY_EVENTS[event_id]
    start_node = event["start"]

    embed = discord.Embed(
        title=event["title"],
        description=event["nodes"][start_node]["text"],
        color=0x5865f2
    )

    view = StoryEventView(p, event_id, start_node)
    await ctx.send(embed=embed, view=view)

