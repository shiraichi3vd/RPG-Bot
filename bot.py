import discord
from discord.ext import commands
import os
import asyncpg
import json
import asyncio

# Retrieve the token from environment variables
TOKEN = os.getenv('DISCORD_TOKEN')
DATABASE_URL = os.getenv('DATABASE_URL')

if not TOKEN:
    print("Error: DISCORD_TOKEN is not set in environment variables.")
    # We won't exit here to allow the script to be imported/checked, but it won't run.

if not DATABASE_URL:
    print("Error: DATABASE_URL is not set.")

# Set up intents
intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix='!', intents=intents)

# Database connection pool
pool = None

async def init_db():
    global pool
    if DATABASE_URL:
        pool = await asyncpg.create_pool(DATABASE_URL)

@bot.event
async def on_ready():
    await init_db()
    print(f'{bot.user} has connected to Discord!')

@bot.command(name='start')
async def start_game(ctx):
    if not pool:
        await ctx.send("Database connection not available.")
        return

    discord_id = str(ctx.author.id)
    name = ctx.author.name

    # Check if user exists
    async with pool.acquire() as conn:
        row = await conn.fetchrow('SELECT * FROM characters WHERE discord_id = $1', discord_id)
        if row:
            await ctx.send(f"You already have a character, {row['name']} (Level {row['level']} {row['char_class']})!")
            return
        
        # Create new character
        # Default stats
        stats = json.dumps({"strength": 10, "dexterity": 10, "intelligence": 10, "constitution": 10})
        char_class = "Warrior" # Default class
        
        await conn.execute('''
            INSERT INTO characters (discord_id, name, char_class, level, experience, stats, is_dead)
            VALUES ($1, $2, $3, 1, 0, $4, FALSE)
        ''', discord_id, name, char_class, stats)
        
        await ctx.send(f"Welcome to the RPG, {name}! Your Warrior has been created.")

@bot.command(name='status')
async def status(ctx):
    if not pool:
        await ctx.send("Database connection not available.")
        return

    discord_id = str(ctx.author.id)
    
    async with pool.acquire() as conn:
        row = await conn.fetchrow('SELECT * FROM characters WHERE discord_id = $1', discord_id)
        if not row:
            await ctx.send("You don't have a character yet. Type !start to begin.")
            return
        
        stats = json.loads(row['stats'])
        msg = (f"**{row['name']}** - Level {row['level']} {row['char_class']}\n"
               f"XP: {row['experience']}\n"
               f"STR: {stats['strength']} | DEX: {stats['dexterity']} | INT: {stats['intelligence']} | CON: {stats['constitution']}")
        await ctx.send(msg)

if __name__ == '__main__':
    if TOKEN:
        bot.run(TOKEN)
    else:
        print("Please set DISCORD_TOKEN in Secrets.")
