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

        # === 生活志向顯示 ===
        life_job = p.get("life_job")
        if life_job and life_job in LIFE_JOBS:
            life_job_text = f"{LIFE_JOBS[life_job]['emoji']} {life_job}"
        else:
            life_job_text = "尚未選擇"

        embed = discord.Embed(
            title=f"📜 （冒險者）{p['name']} 的狀態",
            color=0x3498db
        )

        # === 職業資訊 ===
        embed.add_field(
            name="職業",
            value=(
                f"⚔️ 戰鬥職業：**{p['job']}**\n"
                f"🧭 生活志向：**{life_job_text}**"
            ),
            inline=False
        )

        # === 經驗值 ===
        embed.add_field(
            name="經驗值",
            value=f"📈 EXP：{p.get('exp', 0)} / {p.get('max_exp', 100)}",
            inline=False
        )

        # === 生存狀態（HP / MP / AP）===
        embed.add_field(
            name="生存狀態",
            value=(
                f"❤️ HP：{p['hp']} / {p['max_hp']}　　　"
                f"💙 MP：{p['mp']} / {p['max_mp']}\n"
                f"⚡ AP：{p['ap']} / {p.get('max_ap', 10)}"
            ),
            inline=False
        )

        # === 金錢 ===
        embed.add_field(
            name="金錢",
            value=f"🪙 {p.get('gold', 0)} GP",
            inline=False
        )

        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(Status(bot))
