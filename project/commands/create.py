import discord
from discord.ext import commands

from data.data import load_data, fetch_player
from data.jobs import JOBS
from shop_engine import SHOP_DATA
from create_engine import RollProcessView
from data.items import format_item_effect

class JobSelect(discord.ui.Select):
    def __init__(self):
        options = [discord.SelectOption(label=n) for n in JOBS.keys()]
        super().__init__(placeholder="選擇你的職業...", options=options)
    async def callback(self, interaction: discord.Interaction):
        await interaction.response.edit_message(content=f"選擇職業：**{self.values[0]}**", view=RollProcessView(self.values[0]))

def build_shop_embed(shop_name: str) -> discord.Embed:
    s = SHOP_DATA[shop_name]
    embed = discord.Embed(
        title=f"🏪 {shop_name}",
        description=f"**老闆：{s['owner']}**\n「{s['greet']}」",
        color=0x2ecc71
    )

    lines = []
    for item, price in s["items"].items():
        effect = format_item_effect(item)
        lines.append(f"• **{item}**｜{effect}｜`{price} GP`")

    embed.add_field(name="商品", value="\n".join(lines) if lines else "（目前沒有商品）", inline=False)
    embed.set_footer(text="購買：!buy 店名 物品 數量　例：!buy 樹脂之櫃 應急藥水 2")
    return embed

class CreateCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="create", aliases=["創造角色"])
    async def create(self, ctx):
        if str(ctx.author.id) in load_data():
            return await ctx.send("❌ 已有角色。")

        view = discord.ui.View()
        view.add_item(JobSelect())
        await ctx.send("🔮 選擇職業：", view=view)

async def setup(bot):
  await bot.add_cog(CreateCog(bot))