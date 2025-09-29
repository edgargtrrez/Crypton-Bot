Crypton-Bot/
 ┣ main.py
 ┣ config.json
 ┣ requirements.txt
 ┣ discordbot.service
 ┣ /modules/
 ┃ ┣ moderation.py
 ┃ ┣ warnings.py
 ┃ ┣ attendance.py
 ┃ ┣ security.py
 ┃ ┗ dashboard.py
 ┣ /data/

import discord
from discord.ext import commands
import json
import os

if not os.path.exists("config.json"):
    raise FileNotFoundError("El archivo config.json no existe. Por favor, crea uno antes de iniciar el bot.")

with open("config.json") as f:
    config = json.load(f)

TOKEN = config["token"]
PREFIX = config.get("prefix", "!")
intents = discord.Intents.all()
bot = commands.Bot(command_prefix=PREFIX, intents=intents)

modules = ["moderation", "warnings", "attendance", "security"]
for module in modules:
    try:
        bot.load_extension(f"modules.{module}")
        print(f"✔️ Módulo {module} cargado.")
    except Exception as e:
        print(f"❌ Error cargando módulo {module}: {e}")

@bot.command()
async def ping(ctx):
    await ctx.send("Pong!")

if __name__ == "__main__":
    bot.run(TOKEN)

{
  "token": "MTQyMjI2ODgwNzI1ODQ0MzgwNg.GorBn-.f-Xf_0CtU1oNjPhMPezjyckkTyD7wEi3sfBRVI",
  "prefix": "!",
  "dashboard_user": "admin",
  "dashboard_pass": "cambia-esto"
}

discord.py
flask
aiosqlite

[Unit]
Description=Discord Moderation Bot
After=network.target

[Service]
User=pella
WorkingDirectory=/home/pella/Crypton-Bot
ExecStart=/usr/bin/python3 /home/pella/Crypton-Bot/main.py
Restart=always

[Install]
WantedBy=multi-user.target

import discord
from discord.ext import commands
import os

class Moderation(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        os.makedirs("data", exist_ok=True)

    @commands.command(aliases=["purge"])
    @commands.has_permissions(manage_messages=True)
    async def clear(self, ctx, amount: int):
        await ctx.channel.purge(limit=amount+1)
        await ctx.send(f"{amount} mensajes borrados.", delete_after=3)

    @commands.command()
    @commands.has_permissions(kick_members=True)
    async def kick(self, ctx, member: discord.Member, *, reason=None):
        await member.kick(reason=reason)
        await ctx.send(f"{member} fue expulsado. Razón: {reason}")

    @commands.command()
    @commands.has_permissions(ban_members=True)
    async def ban(self, ctx, member: discord.Member, *, reason=None):
        await member.ban(reason=reason)
        await ctx.send(f"{member} fue baneado. Razón: {reason}")

    @commands.command()
    @commands.has_permissions(ban_members=True)
    async def unban(self, ctx, user_id: int):
        user = await self.bot.fetch_user(user_id)
        await ctx.guild.unban(user)
        await ctx.send(f"{user} fue desbaneado.")

    @commands.command()
    @commands.has_permissions(manage_channels=True)
    async def slowmode(self, ctx, seconds: int):
        await ctx.channel.edit(slowmode_delay=seconds)
        await ctx.send(f"Slowmode a {seconds} segundos.")

    @commands.command()
    @commands.has_permissions(manage_channels=True)
    async def block(self, ctx):
        overwrite = ctx.channel.overwrites_for(ctx.guild.default_role)
        overwrite.send_messages = False
        await ctx.channel.set_permissions(ctx.guild.default_role, overwrite=overwrite)
        await ctx.send("Canal bloqueado.")

    @commands.command()
    @commands.has_permissions(manage_channels=True)
    async def unblock(self, ctx):
        overwrite = ctx.channel.overwrites_for(ctx.guild.default_role)
        overwrite.send_messages = True
        await ctx.channel.set_permissions(ctx.guild.default_role, overwrite=overwrite)
        await ctx.send("Canal desbloqueado.")

    @commands.command()
    async def userinfo(self, ctx, member: discord.Member = None):
        member = member or ctx.author
        roles = [role.mention for role in member.roles if role != ctx.guild.default_role]
        embed = discord.Embed(title=f"Info de {member}", color=member.color)
        embed.add_field(name="ID", value=member.id)
        embed.add_field(name="Roles", value=" ".join(roles) if roles else "Ninguno")
        embed.add_field(name="Ingreso", value=member.joined_at.strftime("%d/%m/%Y"))
        if member.avatar:
            embed.set_thumbnail(url=member.avatar.url)
        await ctx.send(embed=embed)

    @commands.command()
    @commands.has_permissions(manage_messages=True)
    async def say(self, ctx, *, msg):
        await ctx.message.delete()
        await ctx.send(msg)

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def ipban(self, ctx, member: discord.Member):
        path = "data/ipbans.txt"
        with open(path, "a") as f:
            f.write(str(member.id) + "\n")
        await member.ban(reason="Simulación de IP ban")
        await ctx.send(f"{member} fue ipbaneado (simulado).")

    @commands.command()
    @commands.has_permissions(manage_roles=True)
    async def addrole(self, ctx, member: discord.Member, role: discord.Role):
        await member.add_roles(role)
        await ctx.send(f"Dado el rol {role.name} a {member}.")

    @commands.command()
    @commands.has_permissions(manage_roles=True)
    async def removerole(self, ctx, member: discord.Member, role: discord.Role):
        await member.remove_roles(role)
        await ctx.send(f"Removido el rol {role.name} de {member}.")

def setup(bot):
    bot.add_cog(Moderation(bot))
