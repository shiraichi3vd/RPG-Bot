# commands/tools.py
from discord.ext import commands
from data.data import save_data, fetch_player
from life_jobs.tools import TOOL_DEFS, ensure_tools, add_item
from data.items import MATERIAL_TIER, is_tool_ore, is_tool_wood


class ToolCommands(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="tool", aliases=["工具", "做工具"])
    async def tool(self, ctx):
        data, p = await fetch_player(ctx)
        if not p:
            return

        life = p.get("life_job")
        if not life:
            return await ctx.send("你還沒有生活職業，請先用 `!life` 選擇。")

        tool_name = next(
            (t for t, info in TOOL_DEFS.items() if info["life_job"] == life),
            None
        )

        if not tool_name:
            return await ctx.send("你的生活職業目前不需要工具。")

        inv = p.setdefault("inventory", {})

        # === 選一個木材與一個礦物（目前先用最低階）===
        wood_item = next(
            (i for i, qty in inv.items() if qty > 0 and is_tool_wood(i)),
            None
        )

        ore_item = next(
            (i for i, qty in inv.items() if qty > 0 and is_tool_ore(i)),
            None
        )



        if not wood_item or not ore_item:
            return await ctx.send("製作工具需要 1 個木材與 1 個礦物。")

        # 扣材料
        add_item(inv, wood_item, -1)
        add_item(inv, ore_item, -1)

        # === 計算耐久 ===
        wood_tier = MATERIAL_TIER.get(wood_item, 1)
        ore_tier = MATERIAL_TIER.get(ore_item, 1)

        base = TOOL_DEFS[tool_name]["base_dur"]
        final_dur = base + wood_tier * 2 + ore_tier * 2

        tools = ensure_tools(p)
        tools[tool_name] = {"cur": final_dur, "max": final_dur}


        save_data(data)
        await ctx.send(
            f"🧰 你製作了 **{tool_name}**\n"
            f"使用材料：{wood_item} + {ore_item}\n"
            f"🔧 耐久：{final_dur}"
        )

async def setup(bot):
    await bot.add_cog(ToolCommands(bot))
