import os
import discord
from discord.ext import commands
from dotenv import load_dotenv


class EvalBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True

        super().__init__(
            command_prefix="!",
            intents=intents,
            help_command=None
        )

    async def setup_hook(self):
        # Chargement des cogs
        await self.load_extension("cogs.welcome")
        await self.load_extension("cogs.help")
        await self.load_extension("cogs.welcome")


        await self.load_extension("cogs.stats")
        await self.load_extension("cogs.quiz")
        await self.load_extension("cogs.collections")

    async def on_ready(self):
        print(f" Bot connecté en tant que {self.user}")
        print(" CollectVerse est prêt !")


def main():
    load_dotenv()
    token = os.getenv("DISCORD_TOKEN")

    if not token:
        raise RuntimeError(" Token Discord introuvable dans le fichier .env")

    bot = EvalBot()

    @bot.command(name="help")
    async def help_command(ctx):
        embed = discord.Embed(
            title=" Aide CollectVerse",
            description="Commandes disponibles :"
        )
        embed.add_field(name="!daily", value=" Gagner un objet aléatoire", inline=False)
        embed.add_field(name="!inventaire", value=" Voir ta collection", inline=False)
        embed.add_field(name="!vendre <id> <prix>", value="💰 Mettre un objet en vente", inline=False)
        embed.add_field(name="!marche", value="🛒 Voir le marché", inline=False)
        embed.add_field(name="!acheter <index>", value=" Acheter un objet", inline=False)
        embed.add_field(name="!quiz", value=" Mini quiz", inline=False)
        embed.add_field(name="!stats", value=" Statistiques", inline=False)

        await ctx.send(embed=embed)

    bot.run(token)


if __name__ == "__main__":
    main()