import discord

from discord.ext import commands
from data.data import load_data, classify_inventory

def chunk_list(lst, size):
    """把 list 切成每 size 個一組"""
    return [lst[i:i + size] for i in range(0, len(lst), size)]


class BagCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="bag", aliases=["背包"])
    async def bag(self, ctx):
        data = load_data()
        p = data.get(str(ctx.author.id))

        if not p:
            await ctx.send("❌ 找不到角色資料，請先使用 `!create`。")
            return

        gold, mats, consumes, equips, tool_lines, others = classify_inventory(p)

        embed = discord.Embed(
            title=f"🎒 {ctx.author.display_name} 的背包",
            color=discord.Color.blue()
        )

        # ===== 金錢 =====
        embed.add_field(
            name="💰 金錢",
            value=f"{gold} GP",
            inline=False
        )

        MAX_PER_COL = 6

        # ===== 材料 =====
        mat_chunks = chunk_list(mats, MAX_PER_COL)
        mat_text = "\n".join(mat_chunks[0]) if mat_chunks else "（空）"

        # ===== 恢復 =====
        con_chunks = chunk_list(consumes, MAX_PER_COL)
        con_text = "\n".join(con_chunks[0]) if con_chunks else "（空）"

        # ===== 工具 =====
        tool_text = "\n".join(tool_lines) if tool_lines else "（無）"

        # ===== 其他 =====
        oth_chunks = chunk_list(others, MAX_PER_COL)
        oth_text = "\n".join(oth_chunks[0]) if oth_chunks else "（空）"


        # ───────── 第一排 ─────────
        embed.add_field(
            name="📦 材料",
            value=mat_text,
            inline=True
        )
        embed.add_field(
            name="🧪 恢復",
            value=con_text,
            inline=True
        )
        embed.add_field(
            name="\u200b",
            value="\u200b",
            inline=True
        )

        # ───────── 第二排 ─────────
        embed.add_field(
            name="🛠 工具（耐久）",
            value=tool_text,
            inline=True
        )
        embed.add_field(
            name="📂 其他",
            value=oth_text,
            inline=True
        )
        embed.add_field(
            name="\u200b",
            value="\u200b",
            inline=True
        )


        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(BagCog(bot))

