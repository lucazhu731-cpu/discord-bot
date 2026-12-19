import asyncio
import os
import random
import time
from datetime import datetime, timezone

import discord
from discord.ext import commands

description = '''A bot with lots of superpowers.

Type ?help to see all the commands.'''

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix='?', description=description, intents=intents)

last_notice = {}


# ---------------------------------------------------------------- EVENTS

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user} (ID: {bot.user.id})')
    print('------')


@bot.event
async def on_typing(channel, user, when):
    if user.bot:
        return
    now = time.time()
    if now - last_notice.get(user.id, 0) < 60:
        return
    last_notice[user.id] = now
    await channel.send(f"{user.mention}, want to do some math? Try `?add 3 4` 🧮")


@bot.event
async def on_member_join(member):
    """Welcomes new members in the server's system channel."""
    channel = member.guild.system_channel
    if channel:
        await channel.send(f"Welcome {member.mention} to **{member.guild.name}**! 🎉")


@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(f"Something is missing! You also need: {error.param.name}")
    elif isinstance(error, commands.BadArgument):
        await ctx.send("Something you wrote is wrong, check with ?help")
    elif isinstance(error, commands.MissingPermissions):
        await ctx.send("You don't have permission to do this 🚫")
    elif isinstance(error, commands.CommandNotFound):
        return
    else:
        raise error


# ---------------------------------------------------------------- BASIC

@bot.command()
async def add(ctx, left: int, right: int):
    """Adds two numbers."""
    await ctx.send(left + right)


@bot.command()
async def roll(ctx, dice: str):
    """Rolls dice in NdN format (e.g. 2d6)."""
    try:
        rolls, limit = map(int, dice.split('d'))
    except Exception:
        await ctx.send('Format has to be in NdN!')
        return

    result = ', '.join(str(random.randint(1, limit)) for r in range(rolls))
    await ctx.send(result)


@bot.command(description="For when you can't decide")
async def choose(ctx, *choices: str):
    """Picks one of several options."""
    await ctx.send(random.choice(choices))


@bot.command()
async def repeat(ctx, times: int, content='repeating...'):
    """Repeats a message multiple times (max 10)."""
    for i in range(min(times, 10)):
        await ctx.send(content)


@bot.command()
async def joined(ctx, member: discord.Member):
    """Shows when a member joined the server."""
    await ctx.send(f'{member.name} joined {discord.utils.format_dt(member.joined_at)}')


@bot.command()
async def account(ctx, member: discord.Member = None):
    """Shows how old a Discord account is."""
    member = member or ctx.author
    days = (datetime.now(timezone.utc) - member.created_at).days
    years = days // 365
    date = discord.utils.format_dt(member.created_at, style='D')
    await ctx.send(
        f"{member.name}'s account was created on {date}: "
        f"{days} days ago, about {years} years! 🎂"
    )


@bot.group()
async def cool(ctx):
    """Says if a user is cool."""
    if ctx.invoked_subcommand is None:
        await ctx.send(f'No, {ctx.subcommand_passed} is not cool')


@cool.command(name='bot')
async def _bot(ctx):
    """Is the bot cool?"""
    await ctx.send('Yes, the bot is cool.')


@bot.command()
async def mem(ctx):
    """Sends a random image from the images folder."""
    if not os.path.isdir('images') or not os.listdir('images'):
        await ctx.send("The images folder is empty or missing 😕")
        return
    file_list = os.listdir('images')
    random_file = random.choice(file_list)
    with open(f"images/{random_file}", 'rb') as f:
        picture = discord.File(f)
        await ctx.send(file=picture)


# ---------------------------------------------------------------- FUN

@bot.command(name='8ball')
async def eight_ball(ctx, *, question: str):
    """Ask the magic 8-ball a question."""
    answers = [
        "Yes, absolutely! ✅", "Of course!", "All signs point to yes.",
        "Maybe... try again later 🤔", "I'm not sure.",
        "Don't count on it.", "I'd say no ❌", "Absolutely not!",
    ]
    await ctx.send(f"🎱 **{question}**\n{random.choice(answers)}")


@bot.command()
async def coinflip(ctx):
    """Flips a coin."""
    await ctx.send(random.choice(["🪙 **Heads!**", "🪙 **Tails!**"]))


@bot.command()
async def rps(ctx, choice: str):
    """Rock, paper, scissors against the bot: ?rps rock"""
    options = ["rock", "paper", "scissors"]
    choice = choice.lower()
    if choice not in options:
        await ctx.send("Choose between: rock, paper, scissors")
        return
    bot_choice = random.choice(options)
    wins = {"rock": "scissors", "paper": "rock", "scissors": "paper"}
    if choice == bot_choice:
        result = "It's a tie! 🤝"
    elif wins[choice] == bot_choice:
        result = "You won! 🎉"
    else:
        result = "I won! 😎"
    await ctx.send(f"You: **{choice}** | Me: **{bot_choice}**\n{result}")


@bot.command()
async def guess(ctx):
    """Game: guess the number from 1 to 10 (you have 15 seconds)."""
    number = random.randint(1, 10)
    await ctx.send("I'm thinking of a number from 1 to 10. Type it in chat! 🔢")

    def check(m):
        return m.author == ctx.author and m.channel == ctx.channel and m.content.isdigit()

    try:
        msg = await bot.wait_for('message', check=check, timeout=15)
    except asyncio.TimeoutError:
        await ctx.send(f"Time's up! The number was **{number}** ⏰")
        return

    if int(msg.content) == number:
        await ctx.send("Correct! You're a wizard 🧙")
    else:
        await ctx.send(f"Too bad, it was **{number}** 😅")


@bot.command()
async def say(ctx, *, text: str):
    """The bot repeats what you write and deletes your message."""
    try:
        await ctx.message.delete()
    except discord.Forbidden:
        pass
    await ctx.send(text)


# ---------------------------------------------------------------- UTILITY

@bot.command()
async def ping(ctx):
    """Shows the bot's latency."""
    await ctx.send(f"🏓 Pong! {round(bot.latency * 1000)} ms")


@bot.command()
async def avatar(ctx, member: discord.Member = None):
    """Shows a user's profile picture."""
    member = member or ctx.author
    embed = discord.Embed(title=f"{member.display_name}'s avatar", color=discord.Color.blurple())
    embed.set_image(url=member.display_avatar.url)
    await ctx.send(embed=embed)


@bot.command()
async def userinfo(ctx, member: discord.Member = None):
    """Shows a user's info."""
    member = member or ctx.author
    roles = [r.mention for r in member.roles if r.name != "@everyone"]
    embed = discord.Embed(title=member.display_name, color=member.color)
    embed.set_thumbnail(url=member.display_avatar.url)
    embed.add_field(name="ID", value=member.id, inline=False)
    embed.add_field(name="Account created", value=discord.utils.format_dt(member.created_at, 'D'))
    embed.add_field(name="Joined server", value=discord.utils.format_dt(member.joined_at, 'D'))
    embed.add_field(name="Roles", value=", ".join(roles) or "None", inline=False)
    await ctx.send(embed=embed)


@bot.command()
async def serverinfo(ctx):
    """Shows the server's info."""
    g = ctx.guild
    embed = discord.Embed(title=g.name, color=discord.Color.green())
    if g.icon:
        embed.set_thumbnail(url=g.icon.url)
    embed.add_field(name="Members", value=g.member_count)
    embed.add_field(name="Channels", value=len(g.channels))
    embed.add_field(name="Roles", value=len(g.roles))
    embed.add_field(name="Created on", value=discord.utils.format_dt(g.created_at, 'D'))
    embed.add_field(name="Owner", value=g.owner.mention if g.owner else "?")
    await ctx.send(embed=embed)


@bot.command()
async def poll(ctx, question: str, *options: str):
    """Creates a poll: ?poll "Pizza or pasta?" Pizza Pasta"""
    emoji = ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣"]
    if len(options) < 2 or len(options) > 9:
        await ctx.send("You need 2 to 9 options. Example: `?poll \"Pizza or pasta?\" Pizza Pasta`")
        return
    description = "\n".join(f"{emoji[i]} {o}" for i, o in enumerate(options))
    embed = discord.Embed(title=f"📊 {question}", description=description, color=discord.Color.orange())
    message = await ctx.send(embed=embed)
    for i in range(len(options)):
        await message.add_reaction(emoji[i])


@bot.command()
async def remind(ctx, minutes: int, *, text: str):
    """Reminds you after N minutes: ?remind 10 turn off the oven"""
    if minutes < 1 or minutes > 1440:
        await ctx.send("Choose a number of minutes between 1 and 1440.")
        return
    await ctx.send(f"Ok {ctx.author.mention}, I'll remind you in {minutes} minutes ⏰")
    await asyncio.sleep(minutes * 60)
    await ctx.send(f"{ctx.author.mention} ⏰ Reminder: **{text}**")


@bot.command()
async def timer(ctx, seconds: int):
    """Starts a timer in seconds (max 300)."""
    if seconds < 1 or seconds > 300:
        await ctx.send("Choose between 1 and 300 seconds.")
        return
    await ctx.send(f"⏳ {seconds}-second timer started!")
    await asyncio.sleep(seconds)
    await ctx.send(f"{ctx.author.mention} ⏰ Time's up!")


# ---------------------------------------------------------------- MODERATION

@bot.command()
@commands.has_permissions(manage_messages=True)
async def clear(ctx, amount: int):
    """Deletes the last N messages (moderators only)."""
    amount = max(1, min(amount, 100))
    deleted = await ctx.channel.purge(limit=amount + 1)
    notice = await ctx.send(f"🧹 I deleted {len(deleted) - 1} messages.")
    await asyncio.sleep(3)
    await notice.delete()


@bot.command()
@commands.has_permissions(kick_members=True)
async def kick(ctx, member: discord.Member, *, reason: str = "No reason"):
    """Kicks a user (moderators only)."""
    await member.kick(reason=reason)
    await ctx.send(f"👢 {member.name} was kicked. Reason: {reason}")


# ---------------------------------------------------------------- START

# The token must NOT be written in the code. Set it as an environment variable:
#   Mac/Linux:             export DISCORD_TOKEN="your_token"
#   Windows (PowerShell):  $env:DISCORD_TOKEN="your_token"
token = os.getenv("DISCORD_TOKEN")
if not token:
    raise SystemExit("Missing DISCORD_TOKEN environment variable")

bot.run(token)
