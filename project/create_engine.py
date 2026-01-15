import discord
import random
import asyncio

from data.data import load_data, save_data, now_utc
from data.jobs import JOBS
from life_jobs.life_jobs import LIFE_JOB_CD_DAYS, LifeJobView
from gather_engine import exp_to_next

class RollProcessView(discord.ui.View):
    def __init__(self, job_name: str):
        super().__init__(timeout=120)
        self.job_name = job_name

    @discord.ui.button(label="🎲 擲下命運之骰", style=discord.ButtonStyle.primary)
    async def roll(self, interaction: discord.Interaction, button: discord.ui.Button):
        # 1️⃣ 先回應 interaction（一定要）
        await interaction.response.defer()

        # 2️⃣ 用 followup 建立「唯一一則」動畫訊息
        msg = await interaction.followup.send(
            "🎲 [ - , - , - , - , - , - ]",
            wait=True  # ⭐關鍵：確保拿到 Message
        )

        # 3️⃣ 擲骰動畫
        raw_rolls: list[int] = []
        for i in range(6):
            await asyncio.sleep(0.4)
            num = random.randint(1, 10)
            raw_rolls.append(num)

            display = " , ".join(map(str, raw_rolls)) + " , - " * (5 - i)
            await msg.edit(content=f"🎲 [ {display} ]")

        # 4️⃣ 6 取 5
        sorted_rolls = sorted(raw_rolls, reverse=True)
        dropped = sorted_rolls.pop()
        rolls = sorted_rolls

        job_data = JOBS[self.job_name]
        final_stats = {
            job_data["pri"]: rolls.pop(0) + job_data["bonus"],
            job_data["sec"]: rolls.pop(0),
        }

        rest = [a for a in ["STR", "CON", "INT", "DEX", "LUK"] if a not in final_stats]
        random.shuffle(rest)
        for i, attr in enumerate(rest):
            final_stats[attr] = rolls[i]

        # 5️⃣ 計算 HP / MP
        hp = 90 + final_stats["CON"] * job_data["hp_m"]
        mp = 20 + final_stats["INT"] * job_data["mp_m"]

        # 6️⃣ 存角色
        data = load_data()
        data[str(interaction.user.id)] = {
            "name": interaction.user.name,
            "job": self.job_name,
            "stats": final_stats,
            "hp": hp,
            "max_hp": hp,
            "mp": mp,
            "max_mp": mp,
            "ap": 10,
            "max_ap": 10,
            "level": 1,
            "exp": 0,
            "max_exp": exp_to_next(1),
            "last_ap_ts": now_utc().isoformat(),
            "gold": 100,
            "inventory": {"黑麵包": 3, "補給包": 1, "應急藥水": 3},
            "life_job": None,
            "tools": {},
            "location": "斷木哨所",
            "explore_count": 0,
        }
        save_data(data)

        # 7️⃣ 顯示結果
        embed = discord.Embed(
            title=f"⚔️ 冒險者 {interaction.user.name}（創角完成）",
            color=0x2ecc71,
        )
        embed.add_field(name="職業", value=self.job_name, inline=True)
        embed.add_field(name="❤️ HP", value=f"{hp}/{hp}", inline=True)
        embed.add_field(name="💙 MP", value=f"{mp}/{mp}", inline=True)

        s = final_stats
        stats_str = (
            f"STR: `{s['STR']}` | CON: `{s['CON']}` | "
            f"INT: `{s['INT']}` | DEX: `{s['DEX']}` | LUK: `{s['LUK']}`"
        )

        embed.add_field(
            name=f"📊 屬性分配（已捨棄最低分：{dropped}）",
            value=stats_str,
            inline=False
        )
        embed.set_footer(text="歡迎來到斯卡雷諾頓！輸入 !explore 開始你的第一次探索。")

        await msg.edit(content="✅ **命運已定！**", embed=embed)

        # 8️⃣ 進入生活志向選擇
        await interaction.followup.send(
            embed=discord.Embed(
                title="🧭 請選擇你的生活志向",
                description=f"只能選 1 種，冷卻 **{LIFE_JOB_CD_DAYS} 天**",
                color=0x3498db,
            ),
            view=LifeJobView(interaction.user.id),
        )
