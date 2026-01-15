# commands/shop.py
import discord
from discord.ext import commands

from data.data import fetch_player, save_data
from gather_engine import require_in_maps
from shop_engine import SHOP_DATA, ShopMenuView, TavernView


class Shop(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    # -----------------
    # !shop
    # -----------------
    @commands.command(name="shop", aliases=["商店"])
    async def shop(self, ctx):
        data, p = await fetch_player(ctx)
        if not p:
            return

        loc = await require_in_maps(ctx, ["斷木哨所"])
        if not loc:
            return

        embed = discord.Embed(
            title="🏘️ 斷木哨所｜店鋪清單",
            description="點選按鈕查看商品（酒館請用 `!tavern`）。",
            color=0x3498db,
        )
        embed.add_field(
            name="店鋪",
            value="\n".join(
                f"• **{name}**（{s['owner']}）" for name, s in SHOP_DATA.items()
            ),
            inline=False,
        )

        await ctx.send(embed=embed, view=ShopMenuView(ctx.author.id))

    # -----------------
    # !tavern
    # -----------------
    @commands.command(name="tavern", aliases=["酒館"])
    async def tavern(self, ctx):
        data, p = await fetch_player(ctx)
        if not p:
            return

        loc = await require_in_maps(ctx, ["斷木哨所"])
        if not loc:
            return

        embed = discord.Embed(
            title="🏠 巨木之心酒館",
            description="投宿一晚 **80 GP**（24 小時 1 次）。",
            color=0xE67E22,
        )
        await ctx.send(embed=embed, view=TavernView(ctx.author.id))

    # -----------------
    # !buy
    # -----------------
    @commands.command(name="buy", aliases=["購買"])
    async def buy(self, ctx, item_name: str, amount: int = 1):
        if amount <= 0:
            return await ctx.send("❌ 數量必須大於 0。")

        data, p = await fetch_player(ctx)
        if not p:
            return

        matched_shops = []
        for shop_name, shop in SHOP_DATA.items():
            if item_name in shop["items"]:
                matched_shops.append((shop_name, shop))

        if not matched_shops:
            return await ctx.send(f"❌ 沒有任何店鋪販售 **{item_name}**。")

        shop_name, shop = matched_shops[0]
        price = shop["items"][item_name]
        total_cost = price * amount

        if p["gold"] < total_cost:
            return await ctx.send(
                f"💰 金錢不足，需要 `{total_cost} GP`（你目前有 `{p['gold']} GP`）。"
            )

        p["gold"] -= total_cost
        p.setdefault("inventory", {})
        p["inventory"][item_name] = p["inventory"].get(item_name, 0) + amount

        save_data(data)

        await ctx.send(
            f"🛒 你在 **{shop_name}** 購買了 **{item_name} x{amount}**（-{total_cost} GP）。"
        )


async def setup(bot):
    await bot.add_cog(Shop(bot))
