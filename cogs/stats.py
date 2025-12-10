import discord
from discord.ext import commands

from storage import load_users, save_users


class Stats(commands.Cog):
    """Cog responsable des statistiques des utilisateurs."""

    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    def _get_or_create_user(self, user_id: int) -> dict:
        users = load_users()
        key = str(user_id)
        if key not in users:
            users[key] = {
                "messages": 0,
                "commands_used": 0,
                "xp": 0,
            }
            save_users(users)
        return users[key]

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message) -> None:
        if message.author.bot:
            return

        users = load_users()
        key = str(message.author.id)
        user = users.get(key, {"messages": 0, "commands_used": 0, "xp": 0})

        user["messages"] += 1
        user["xp"] += 1
        users[key] = user
        save_users(users)

        await self.bot.process_commands(message)

    @commands.command(name="start")
    async def start(self, ctx: commands.Context) -> None:
        """Initialise ton profil de stats."""
        users = load_users()
        key = str(ctx.author.id)

        if key in users:
            await ctx.send("Ton profil existe déjà, tu peux utiliser !stats.")
            return

        users[key] = {"messages": 0, "commands_used": 0, "xp": 0}
        save_users(users)
        await ctx.send("Profil créé. Tu peux maintenant utiliser !stats.")

    @commands.command(name="stats")
    async def stats(self, ctx: commands.Context, member: discord.Member | None = None) -> None:
        """Affiche les stats d’un utilisateur."""
        target = member or ctx.author
        users = load_users()
        key = str(target.id)
        data = users.get(key)

        if data is None:
            await ctx.send(f"Aucun profil trouvé pour {target.mention}. Utilise `!start` d'abord.")
            return

        data["commands_used"] += 1
        users[key] = data
        save_users(users)

        embed = discord.Embed(
            title=f"Statistiques de {target.display_name}",
            description="Suivi de ton activité sur le serveur.",
        )
        embed.add_field(name="Messages envoyés", value=str(data["messages"]))
        embed.add_field(name="Commandes utilisées", value=str(data["commands_used"]))
        embed.add_field(name="XP", value=str(data["xp"]))

        await ctx.send(embed=embed)


async def setup(bot: commands.Bot) -> None:
    """Point d'entrée requis par discord.py pour charger le cog."""
    await bot.add_cog(Stats(bot))
