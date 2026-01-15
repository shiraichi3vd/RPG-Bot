import discord
from discord.ext import commands
import os
import asyncio

from ap_task import ap_recovery  # tasks.loop
from pathlib import Path

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(
    command_prefix="!",
    intents=intents,
    case_insensitive=True
)

@bot.event
async def on_ready():
    if not ap_recovery.is_running():
        ap_recovery.start()
    print(f"✅ {bot.user} 已上線")

async def load_commands():
    commands_dir = Path(__file__).parent / "commands"
    for file in commands_dir.iterdir():
        if file.suffix == ".py" and not file.name.startswith("_"):
            await bot.load_extension(f"commands.{file.stem}")

async def main():
    token = os.getenv("DISCORD_TOKEN")
    if not token:
        raise RuntimeError("❌ 沒有設定 DISCORD_TOKEN")

    await load_commands()
    await bot.start(token)

@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound):
        return
    raise error

if __name__ == "__main__":
    asyncio.run(main())
