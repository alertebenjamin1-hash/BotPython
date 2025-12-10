# cogs/welcome.py
import discord
from discord.ext import commands

WELCOME_CHANNEL_ID = 1341612007593349170


class Welcome(commands.Cog):
    """Cog qui gère le message de bienvenue."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        """Envoie un message de bienvenue quand quelqu'un rejoint le serveur."""
        channel = member.guild.get_channel(WELCOME_CHANNEL_ID)
        if channel is None:
            return  # salon introuvable, on ne fait rien

        embed = discord.Embed(
            title=f"Bienvenue, {member.display_name} ! ",
            description=(
                "Nous sommes ravis de t'accueillir sur le serveur.\n\n"
                " **Découvre CollectVerse :**\n"
                "Tu peux commencer ta collection immédiatement.\n\n"
                "**Commandes essentielles pour démarrer :**\n"
                "`!start` – Créer ton profil\n"
                "`!daily` – Récompense quotidienne (objets + pièces)\n"
                "`!inventaire` – Voir tes objets\n"
                "`!solde` – Voir ton argent\n"
                "`!marche` – Voir le marché\n"
                "`!stats` – Voir ta progression\n\n"
                " Tape `!help` pour la liste complète des commandes."
            ),
        )

        embed.set_thumbnail(url=member.display_avatar.url)

        await channel.send(content=f"Salut {member.mention} !", embed=embed)


async def setup(bot: commands.Bot):
    await bot.add_cog(Welcome(bot))
