import discord
import datetime as dt

from data.data import now_utc, load_data, save_data
from data.items import format_item_effect

# =====================
# 商店資料
# =====================

SHOP_DATA = {
    "樹脂之櫃": {
        "owner": "潔思敏",
        "greet": "有什麼需要的，儘管跟我說。",
        "items": {
            "藥草": 6,
            "應急藥水": 15,
            "治療藥水": 30,
            "樹脂醒神露": 12,
            "松針秘釀": 22,
        },
    },
    "薪火食堂": {
        "owner": "米拉",
        "greet": "肚子餓了嗎？這裡有些食物能填飽肚子。",
        "items": {
            "黑麵包": 10,
            "特製肉乾": 25,
            "薪火燉肉": 35,
        },
    },
    "巡道補給": {
        "owner": "諾亞",
        "greet": "離主要城鎮還有段路，多帶點補給品吧！",
        "items": {
            "乾糧組": 18,
            "補給包": 45,
            "簡易帳篷": 28,
        },
    },
}

# =====================
# 酒館設定
# =====================

INN_COST = 80
INN_CD_HOURS = 24


def can_inn(p: dict) -> tuple[bool, int]:
    last = p.get("last_inn")
    if not last:
        return True, 0

    last_dt = dt.datetime.fromisoformat(last)
    if last_dt.tzinfo is None:
        last_dt = last_dt.replace(tzinfo=dt.timezone.utc)

    elapsed = now_utc() - last_dt
    cd = dt.timedelta(hours=INN_CD_HOURS)

    if elapsed >= cd:
        return True, 0

    remain_min = int((cd - elapsed).total_seconds() // 60) + 1
    return False, remain_min


# =====================
# Embed 建立
# =====================


def build_shop_embed(shop_name: str) -> discord.Embed:
    s = SHOP_DATA[shop_name]
    embed = discord.Embed(
        title=f"🏪 {shop_name}",
        description=f"**老闆：{s['owner']}**\n「{s['greet']}」",
        color=0x2ecc71,
    )

    lines = []
    for item, price in s["items"].items():
        effect = format_item_effect(item)
        lines.append(f"• **{item}**｜{effect}｜`{price} GP`")

    embed.add_field(
        name="商品",
        value="\n".join(lines) if lines else "（目前沒有商品）",
        inline=False,
    )
    embed.set_footer(text="購買：!buy 物品 數量")
    return embed


# =====================
# View：商店選單
# =====================


class ShopMenuView(discord.ui.View):

    def __init__(self, owner_id: int):
        super().__init__(timeout=60)
        self.owner_id = owner_id

    async def interaction_check(self,
                                interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.owner_id:
            await interaction.response.send_message("這不是你的商店選單。",
                                                    ephemeral=True)
            return False
        return True

    @discord.ui.button(label="🧪 樹脂之櫃", style=discord.ButtonStyle.primary)
    async def shop_herb(self, interaction: discord.Interaction, _):
        await interaction.response.edit_message(
            embed=build_shop_embed("樹脂之櫃"),
            view=ShopDetailView(self.owner_id),
        )

    @discord.ui.button(label="🍲 薪火食堂", style=discord.ButtonStyle.primary)
    async def shop_food(self, interaction: discord.Interaction, _):
        await interaction.response.edit_message(
            embed=build_shop_embed("薪火食堂"),
            view=ShopDetailView(self.owner_id),
        )

    @discord.ui.button(label="🧺 巡道補給", style=discord.ButtonStyle.primary)
    async def shop_supply(self, interaction: discord.Interaction, _):
        await interaction.response.edit_message(
            embed=build_shop_embed("巡道補給"),
            view=ShopDetailView(self.owner_id),
        )


class ShopDetailView(discord.ui.View):

    def __init__(self, owner_id: int):
        super().__init__(timeout=60)
        self.owner_id = owner_id

    async def interaction_check(self,
                                interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.owner_id:
            await interaction.response.send_message("這不是你的商店介面。",
                                                    ephemeral=True)
            return False
        return True

    @discord.ui.button(label="⬅️ 返回店鋪清單", style=discord.ButtonStyle.secondary)
    async def back(self, interaction: discord.Interaction, _):
        embed = discord.Embed(
            title="🏘️ 斷木哨所｜店鋪清單",
            description="點選按鈕查看商品（酒館請用 `!tavern`）。",
            color=0x3498db,
        )
        embed.add_field(
            name="店鋪",
            value="\n".join(f"• **{name}**（{s['owner']}）"
                            for name, s in SHOP_DATA.items()),
            inline=False,
        )
        await interaction.response.edit_message(embed=embed,
                                                view=ShopMenuView(
                                                    self.owner_id))


# =====================
# View：酒館
# =====================


class TavernView(discord.ui.View):

    def __init__(self, owner_id: int):
        super().__init__(timeout=60)
        self.owner_id = owner_id

    @discord.ui.button(label="🛌 投宿（80 GP）", style=discord.ButtonStyle.green)
    async def inn(self, interaction: discord.Interaction, _):
        if interaction.user.id != self.owner_id:
            return

        data = load_data()
        p = data.get(str(self.owner_id))
        if not p:
            return

        if p["gold"] < INN_COST:
            return await interaction.response.send_message("💰 金錢不足。",
                                                           ephemeral=True)

        ok, remain = can_inn(p)
        if not ok:
            return await interaction.response.send_message(
                f"⏳ 今天已投宿過，還需等待 **{remain} 分鐘**。",
                ephemeral=True,
            )

        p["gold"] -= INN_COST
        p["hp"] = p["max_hp"]
        p["mp"] = p["max_mp"]
        p["ap"] = p.get("max_ap", 10)
        p["last_ap_ts"] = now_utc().isoformat()
        p["last_inn"] = now_utc().isoformat()

        save_data(data)
        await interaction.response.edit_message(
            content="🌙 你在巨木之心休息了一晚，狀態全滿。",
            view=None,
        )

