import random
import uuid
import discord
from discord.ext import commands
from storage import load_users, save_users
from pathlib import Path
import json

MARKET_FILE = Path("data/market.json")

RARETES = {
    "commun": 60,
    "rare": 25,
    "epique": 10,
    "legendaire": 5,
}

OBJETS = {
    "commun": ["Carte usée", "Porte-clé ancien", "Livre poussiéreux"],
    "rare": ["Montre vintage", "Casque collector", "Statue antique"],
    "epique": ["Épée mythique", "Relique sacrée", "Artefact ancien"],
    "legendaire": ["Couronne perdue", "Orbe divin", "Fragment céleste"],
}


class Collections(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    def _get_user(self, user_id: int) -> dict:
        users = load_users()
        key = str(user_id)

        if key not in users:
            users[key] = {
                "money": 100,
                "inventory": [],
                "xp": 0
            }
            save_users(users)

        return users[key]

    @commands.command(name="daily")
    async def daily(self, ctx: commands.Context):
        users = load_users()
        user = self._get_user(ctx.author.id)

        rarity = random.choices(
            population=list(RARETES.keys()),
            weights=list(RARETES.values())
        )[0]

        item_name = random.choice(OBJETS[rarity])

        item = {
            "id": str(uuid.uuid4())[:8],
            "name": item_name,
            "rarity": rarity
        }

        user["inventory"].append(item)
        user["xp"] += 5
        users[str(ctx.author.id)] = user
        save_users(users)

        await ctx.send(
            f" Tu as reçu : **{item_name}** ({rarity.upper()})"
        )

    @commands.command(name="inventaire")
    async def inventaire(self, ctx: commands.Context):
        user = self._get_user(ctx.author.id)

        if not user["inventory"]:
            await ctx.send("Ton inventaire est vide.")
            return

        description = ""
        for obj in user["inventory"]:
            description += f"• `{obj['id']}` - {obj['name']} ({obj['rarity']})\n"

        embed = discord.Embed(
            title=f"Inventaire de {ctx.author.display_name}",
            description=description
        )

        await ctx.send(embed=embed)

    @commands.command(name="vendre")
    async def vendre(self, ctx: commands.Context, item_id: str, prix: int):
        users = load_users()
        user = self._get_user(ctx.author.id)

        item = next((i for i in user["inventory"] if i["id"] == item_id), None)

        if not item:
            await ctx.send("Objet introuvable.")
            return

        user["inventory"].remove(item)
        save_users(users)

        market = json.loads(MARKET_FILE.read_text())
        market.append({
            "seller": ctx.author.id,
            "item": item,
            "price": prix
        })

        MARKET_FILE.write_text(json.dumps(market, indent=4))

        await ctx.send(
            f" Objet **{item['name']}** mis en vente pour {prix} pièces."
        )

    @commands.command(name="marche")
    async def marche(self, ctx: commands.Context):
        market = json.loads(MARKET_FILE.read_text())

        if not market:
            await ctx.send("Le marché est vide.")
            return

        description = ""
        for i, offer in enumerate(market):
            item = offer["item"]
            description += (
                f"{i} - {item['name']} ({item['rarity']}) → {offer['price']} pièces\n"
            )

        embed = discord.Embed(title="🛒 Marché", description=description)
        await ctx.send(embed=embed)

    @commands.command(name="acheter")
    async def acheter(self, ctx: commands.Context, index: int):
        users = load_users()
        buyer = self._get_user(ctx.author.id)

        market = json.loads(MARKET_FILE.read_text())

        if index < 0 or index >= len(market):
            await ctx.send("Index invalide.")
            return

        offer = market[index]
        price = offer["price"]
        seller_id = str(offer["seller"])

        if buyer["money"] < price:
            await ctx.send("Fonds insuffisants.")
            return

        buyer["money"] -= price
        buyer["inventory"].append(offer["item"])

        users[seller_id]["money"] += price

        market.pop(index)

        save_users(users)
        MARKET_FILE.write_text(json.dumps(market, indent=4))

        await ctx.send(" Achat effectué avec succès.")


async def setup(bot: commands.Bot):
    await bot.add_cog(Collections(bot))
