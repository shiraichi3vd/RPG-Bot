import discord
from discord.ext import commands
from data.data import load_data, save_data

class DeleteConfirmView(discord.ui.View):
    def __init__(self, user_id):
        super().__init__(timeout=30)
        self.user_id = str(user_id)
    
    # 🔴 確認刪除
    @discord.ui.button(label="確認刪除", style=discord.ButtonStyle.danger)
    async def confirm(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()

        if str(interaction.user.id) != self.user_id:
            return await interaction.followup.send(
                "❌ 這不是你的刪除按鈕。",
                ephemeral=True
            )

        data = load_data()
        if self.user_id in data:
            del data[self.user_id]
            save_data(data)

        await interaction.edit_original_response(
            content="💥 角色已從史冊中抹除。",
            view=None
        )

    # 🟢 取消刪除
    @discord.ui.button(label="取消", style=discord.ButtonStyle.secondary)
    async def cancel(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()

        if str(interaction.user.id) != self.user_id:
            return await interaction.followup.send(
                "❌ 這不是你的操作。",
                ephemeral=True
            )

        await interaction.edit_original_response(
            content="❎ 已取消刪除角色。",
            view=None
        )

@commands.command(name="delete", aliases=["刪除角色"])
async def delete(ctx):
    await ctx.send(
        "⚠️ 確定要刪除角色？",
        view=DeleteConfirmView(ctx.author.id)
    )

async def setup(bot):
    bot.add_command(delete)

