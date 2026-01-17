import discord
import random
import asyncio

from data.data import load_data, save_data, now_utc
from data.jobs import JOBS
from life_jobs.life_jobs import LIFE_JOB_CD_DAYS, LifeJobView
from gather_engine import exp_to_next
from data.combat_calc import recalc_combat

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

        # ====== 3️⃣ 擲骰動畫（8 取 7）======
        raw_rolls: list[int] = []
        for i in range(8):
            await asyncio.sleep(0.35)
            num = random.randint(1, 10)
            raw_rolls.append(num)

            display = " , ".join(map(str, raw_rolls)) + " , - " * (7 - i)
            await msg.edit(content=f"🎲 [ {display} ]")

        # ====== 捨棄最低 1 顆 ======
        sorted_rolls = sorted(raw_rolls, reverse=True)
        dropped = sorted_rolls.pop()   # 最低那顆
        rolls = sorted_rolls           # 剩 7 顆

        # ====== 套用職業主 / 副能力 ======
        job_data = JOBS[self.job_name]

        final_stats = {}

        # 主能力
        pri = job_data["pri"]
        final_stats[pri] = rolls.pop(0) + 2

        # 副能力
        sec = job_data["sec"]
        final_stats[sec] = rolls.pop(0) + 1

        # ====== 剩餘能力隨機分配 ======
        ABILITY_KEYS = ["STR", "DEX", "CON", "INT", "WIS", "CHA", "LUK"]
        rest_keys = [k for k in ABILITY_KEYS if k not in final_stats]

        random.shuffle(rest_keys)
        for i, key in enumerate(rest_keys):
            final_stats[key] = rolls[i]


        # 5️⃣ 計算 HP / MP
        hp = 90 + final_stats["CON"] * job_data["hp_m"]
        mp = 20 + final_stats["INT"] * job_data["mp_m"]

        # 6️⃣ 存角色
        data = load_data()
        data[str(interaction.user.id)] = {
            # ===== 基本資訊 =====
            "name": interaction.user.name,
            "job": self.job_name,
            "level": 1,
            "exp": 0,
            "max_exp": exp_to_next(1),

            # ===== 能力值（base，不直接被裝備改）=====
            "abilities": {
                "STR": final_stats["STR"],
                "DEX": final_stats["DEX"],
                "CON": final_stats["CON"],
                "INT": final_stats["INT"],
                "WIS": final_stats["WIS"],
                "CHA": final_stats["CHA"],
                "LUK": final_stats["LUK"],
            },

            # ===== 資源（runtime，會變動）=====
            "resources": {
                "hp": hp,
                "mp": mp,
                "ap": 10,
            },

            # ===== 上限（由能力 / 等級 / 裝備決定）=====
            "limits": {
                "max_hp": hp,
                "max_mp": mp,
                "max_ap": 10,
            },

            # ===== 戰鬥數值（derived，之後可整層重算）=====
            "combat": {
                "ATK": 0,
                "DEF": 0,
                "HIT": 0,
                "EVA": 0,
                "CRI": 0,
            },

            # ===== 其他系統資料 =====
            "last_ap_ts": now_utc().isoformat(),
            "gold": 100,
            "inventory": {
                "黑麵包": 3,
                "補給包": 1,
                "應急藥水": 3,
            },
            "life_job": None,
            "tools": {},
            "location": "斷木哨所",

            # 探索相關
            "explore_count": 0,
            "explore_counts": {},
            "unlocks": {},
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
            f"STR: `{s['STR']}` | DEX: `{s['DEX']}` | CON: `{s['CON']}`\n"
            f"INT: `{s['INT']}` | WIS: `{s['WIS']}` | CHA: `{s['CHA']}` | LUK: `{s['LUK']}`"
        )

        embed.add_field(
            name=f"📊 屬性分配（已捨棄最低分：{dropped}）",
            value=stats_str,
            inline=False
        )
        embed.set_footer(text="歡迎來到史卡雷諾頓！在 地圖頻道 輸入 !explore 開始你的第一次探索。")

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
        recalc_combat(data[str(interaction.user.id)])
        save_data(data)