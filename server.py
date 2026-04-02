from flask import Flask
from threading import Thread
import os
import discord
from discord.ext import commands

app = Flask('')

@app.route('/')
def home():
    return "Bot is alive!"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()

# ---- Your Discord Bot ----
keep_alive()

bot = commands.Bot(command_prefix="!")

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user}')

bot.run(os.getenv("TOKEN"))