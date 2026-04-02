import discord
from discord.ext import commands
import asyncio
import os
from dotenv import load_dotenv

# ---- Load .env ----
load_dotenv()
TOKEN = os.getenv("TOKEN")

# ---- DEBUG: Check token ----
if TOKEN is None:
    raise ValueError(
        "❌ TOKEN not found! Please check your .env file.\n"
        "Make sure it is in the same folder as this script, named exactly '.env',\n"
        "and contains a line like: TOKEN=your_bot_token_here"
    )

print("✅ TOKEN loaded successfully!")

# ---- Intents ----
intents = discord.Intents.default()
intents.messages = True
intents.guilds = True
intents.message_content = True
intents.members = True  # Needed for invite tracking

bot = commands.Bot(command_prefix="!", intents=intents)

# ---- Invite cache ----
invites = {}

# ---- Track ticket channels ----
processed_channels = set()

# ---- Bot Ready ----
@bot.event
async def on_ready():
    print(f"✅ Logged in as {bot.user}")

    # Cache invites for each guild
    for guild in bot.guilds:
        invites[guild.id] = await guild.invites()

# ---- Invite Tracker ----
@bot.event
async def on_member_join(member):
    guild = member.guild

    new_invites = await guild.invites()
    old_invites = invites.get(guild.id, [])

    inviter = None

    for invite in new_invites:
        for old_invite in old_invites:
            if invite.code == old_invite.code and invite.uses > old_invite.uses:
                inviter = invite.inviter
                break

    # Update cache
    invites[guild.id] = new_invites

    # Send welcome message
    channel = discord.utils.get(guild.text_channels, name="welcome")  # CHANGE THIS

    if channel:
        if inviter:
            await channel.send(
                f"🎉 Welcome {member.mention}!\nInvited by: {inviter.mention} 👥"
            )
        else:
            await channel.send(
                f"🎉 Welcome {member.mention}!\nInviter not found."
            )

# ---- Ticket Auto Message ----
@bot.event
async def on_message(message):
    if message.author.bot:
        return

    channel = message.channel

    if not isinstance(channel, discord.TextChannel):
        return

    # Only ticket channels
    if not channel.name.startswith("ticket"):
        await bot.process_commands(message)
        return

    # First message only
    if channel.id not in processed_channels:
        processed_channels.add(channel.id)

        await asyncio.sleep(5)

        # Claim message (dynamic name)
        claim_embed = discord.Embed(
            description=f"@Tickets | **Lucas Birk** is now handling this ticket",
            color=0x2f3136
        )
        claim_embed.set_author(name="Tickets")
        await channel.send(embed=claim_embed)

        # Session embed
        embed = discord.Embed(
            title="📩 Session Initialized",
            description=f"**Agent:** @Tickets | Lucas Birk\n**Response Time:** less than 1 min\n**Status:** 🧍 Human-review",
            color=0x2b2d31
        )
        embed.set_thumbnail(url="https://i.imgur.com/2hS2PWY.jpeg")
        embed.add_field(
            name="🛡️ Verification Status",
            value="`Verified Support Specialist`",
            inline=False
        )
        await channel.send(embed=embed)

        print(f"✅ Sent embeds in {channel.name}")

    await bot.process_commands(message)

# ---- Run Bot ----
bot.run(TOKEN)