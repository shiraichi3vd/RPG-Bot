import discord
from discord.ext import commands
from data.data import fetch_player
from life_jobs.life_jobs import LIFE_JOBS



class Status(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="status", aliases=["狀態"])
    async def status(self, ctx):
        data, p = await fetch_player(ctx)
        if not p:
            return

        # ===== 生活志向顯示 =====
        life_job = p.get("life_job")
        if life_job and life_job in LIFE_JOBS:
            life_job_text = f"{LIFE_JOBS[life_job]['emoji']} {life_job}"
        else:
            life_job_text = "尚未選擇"

        # ===== 取新結構（防呆）=====
        abilities = p.get("abilities", {})
        resources = p.get("resources", {})
        limits = p.get("limits", {})
        combat = p.get("combat", {})

        embed = discord.Embed(
            title=f"📜 （冒險者）{p['name']} 的狀態",
            color=0x3498db
        )

        # ===== 職業資訊 =====
        embed.add_field(
            name="職業",
            value=(
                f"⚔️ 戰鬥職業：**{p['job']}**\n"
                f"🧭 生活志向：**{life_job_text}**"
            ),
            inline=False
        )

        # ===== 經驗值 =====
        embed.add_field(
            name="經驗值",
            value=f"📈 EXP：{p.get('exp', 0)} / {p.get('max_exp', 0)}",
            inline=False
        )

        # ===== 生存狀態（新結構）=====
        embed.add_field(
            name="生存狀態",
            value=(
                f"❤️ HP：{resources.get('hp', 0)} / {limits.get('max_hp', 0)}　　　"
                f"💙 MP：{resources.get('mp', 0)} / {limits.get('max_mp', 0)}\n"
                f"⚡ AP：{resources.get('ap', 0)} / {limits.get('max_ap', 0)}"
            ),
            inline=False
        )

        # ===== 能力值（7 項）=====
        embed.add_field(
            name="能力值",
            value=(
                f"STR `{abilities.get('STR', 0)}` | "
                f"DEX `{abilities.get('DEX', 0)}` | "
                f"CON `{abilities.get('CON', 0)}` | "
                f"INT `{abilities.get('INT', 0)}`\n"
                f"WIS `{abilities.get('WIS', 0)}` | "
                f"CHA `{abilities.get('CHA', 0)}` | "
                f"LUK `{abilities.get('LUK', 0)}`"
            ),
            inline=False
        )

        # ===== 戰鬥數值（先顯示，不計算）=====
        embed.add_field(
            name="戰鬥數值",
            value=(
                f"ATK `{combat.get('ATK', 0)}` | "
                f"DEF `{combat.get('DEF', 0)}` | "
                f"HIT `{combat.get('HIT', 0)}`\n"
                f"EVA `{combat.get('EVA', 0)}` | "
                f"CRI `{combat.get('CRI', 0)}`"
            ),
            inline=False
        )

        # ===== 金錢 =====
        embed.add_field(
            name="金錢",
            value=f"🪙 {p.get('gold', 0)} GP",
            inline=False
        )

        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(Status(bot))
