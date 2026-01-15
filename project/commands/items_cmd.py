from discord.ext import commands
from data.data import load_data, save_data
from data.items import ITEMS


class ItemsCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="use", aliases=["使用"])
    async def use(self, ctx, item: str):
        data = load_data()
        p = data.get(str(ctx.author.id))
        if not p:
            return await ctx.send("❌ 請先創建角色。")

        if item not in p["inventory"] or p["inventory"][item] <= 0:
            return await ctx.send("❌ 你沒有這個道具。")

        if item not in ITEMS:
            return await ctx.send("❌ 這個道具無法使用。")

        eff = ITEMS[item]
        msg = []

        # HP 固定
        if "hp_flat" in eff:
            heal = eff["hp_flat"]
            p["hp"] = min(p["max_hp"], p["hp"] + heal)
            msg.append(f"❤️ HP +{heal}")

        # HP 百分比
        if "hp_pct" in eff:
            heal = round(p["max_hp"] * eff["hp_pct"])
            p["hp"] = min(p["max_hp"], p["hp"] + heal)
            msg.append(f"❤️ HP +{heal}")

        # MP 百分比
        if "mp_pct" in eff:
            heal = round(p["max_mp"] * eff["mp_pct"])
            p["mp"] = min(p["max_mp"], p["mp"] + heal)
            msg.append(f"💙 MP +{heal}")

        # AP
        if "ap" in eff:
            p["ap"] = min(p.get("max_ap", 10), p["ap"] + eff["ap"])
            msg.append(f"⚡ AP +{eff['ap']}")

        p["inventory"][item] -= 1
        if p["inventory"][item] <= 0:
            del p["inventory"][item]

        save_data(data)
        await ctx.send(f"✅ 使用 **{item}**：{' / '.join(msg)}")


async def setup(bot):
    await bot.add_cog(ItemsCog(bot))
