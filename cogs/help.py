# cogs/help.py
import discord
from discord.ext import commands


class Help(commands.Cog):
    """Commandes d'aide pour CollectVerse."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.command(name="help")
    async def help_command(self, ctx: commands.Context):
        """Affiche la liste des commandes du bot."""
        embed = discord.Embed(
            title=" CollectVerse – Aide",
            description="Voici les commandes principales du bot :",
        )

        embed.add_field(
            name=" Démarrage",
            value=(
                "`!start`  Créer ton profil de joueur\n"
                "`!daily`  Récompense quotidienne (objets + pièces)"
            ),
            inline=False,
        )

        embed.add_field(
            name=" Inventaire & profil",
            value=(
                "`!inventaire` Voir tes objets\n"
                "`!solde` Voir ton argent\n"
                "`!stats`  Voir tes statistiques (messages, commandes, XP)"
            ),
            inline=False,
        )

        embed.add_field(
            name=" Marché",
            value=(
                "`!vendre <id> <prix>` – Vendre un objet\n"
                "`!marche` – Voir le marché\n"
                "`!acheter <index>` – Acheter un objet du marché"
            ),
            inline=False,
        )

        embed.add_field(
            name=" Quiz",
            value="`!quiz` – Lancer un quiz pour gagner de l'XP (si tu l’as gardé)",
            inline=False,
        )

        embed.set_footer(text="Commence par : !start puis !daily")

        await ctx.send(embed=embed)


async def setup(bot: commands.Bot):
    await bot.add_cog(Help(bot))
