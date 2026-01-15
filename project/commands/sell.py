# commands/sell.py
from discord.ext import commands
from data.data import fetch_player, save_data
from data.items_price import ITEM_PRICES, SELL_RATE


class SellCommands(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="sell", aliases=["販售", "出售"])
    async def sell(self, ctx, item: str, amount: str = "1"):
        data, p = await fetch_player(ctx)
        if not p:
            return

        inv = p.get("inventory", {})

        if item not in inv:
            return await ctx.send("❌ 你沒有這個物品。")

        if item not in ITEM_PRICES:
            return await ctx.send("❌ 這個物品無法販售給系統。")

        # 數量處理
        if amount == "all":
            qty = inv[item]
        else:
            try:
                qty = int(amount)
            except ValueError:
                return await ctx.send("❌ 數量請輸入數字或 all。")

        if qty <= 0:
            return await ctx.send("❌ 數量必須大於 0。")

        if inv[item] < qty:
            return await ctx.send("❌ 你沒有那麼多。")

        unit_price = ITEM_PRICES[item]
        sell_price = int(unit_price * SELL_RATE)
        total = sell_price * qty

        # 扣物品
        inv[item] -= qty
        if inv[item] <= 0:
            inv.pop(item)

        # 加錢
        p["gold"] = p.get("gold", 0) + total
        save_data(data)

        await ctx.send(
            f"💰 你出售了 **{item} x{qty}**\n"
            f"單價：{sell_price} GP（回收 {int(SELL_RATE*100)}%）\n"
            f"獲得：**{total} GP**"
        )


async def setup(bot):
    await bot.add_cog(SellCommands(bot))
