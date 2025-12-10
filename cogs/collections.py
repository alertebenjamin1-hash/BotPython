import random
import uuid
import json
from pathlib import Path

import discord
from discord.ext import commands

from storage import load_users, save_users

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

GAIN_ARGENT = {
    "commun": 10,
    "rare": 25,
    "epique": 50,
    "legendaire": 100,
}


def _ensure_market() -> None:
    """S’assure que le fichier du marché existe."""
    if not MARKET_FILE.exists():
        MARKET_FILE.write_text("[]", encoding="utf-8")


class Collections(commands.Cog):
    """Gestion de l'économie et des collections."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot
        _ensure_market()

    def _get_user(self, user_id: int) -> dict:
        """Récupère un utilisateur et crée les clés manquantes si besoin."""
        users = load_users()
        key = str(user_id)

        user = users.get(key, {})
        user.setdefault("money", 100)
        user.setdefault("inventory", [])
        user.setdefault("xp", 0)
        user.setdefault("messages", 0)
        user.setdefault("commands_used", 0)
        user.setdefault("quiz_score", 0)

        users[key] = user
        save_users(users)
        return user

    # ----------------- COMMANDES -----------------

    @commands.command(name="solde")
    async def solde(self, ctx: commands.Context):
        """Affiche l'argent du joueur."""
        user = self._get_user(ctx.author.id)
        await ctx.send(f" {ctx.author.mention}, tu as **{user['money']} pièces**.")

    @commands.command(name="daily")
    async def daily(self, ctx: commands.Context):
        """Donne un objet aléatoire et un peu d’argent."""
        user = self._get_user(ctx.author.id)

        rarity = random.choices(
            population=list(RARETES.keys()),
            weights=list(RARETES.values()),
        )[0]
        name = random.choice(OBJETS[rarity])

        item = {
            "id": str(uuid.uuid4())[:8],
            "name": name,
            "rarity": rarity,
        }

        # on s’assure encore une fois que la clé existe (anti-bug)
        if "inventory" not in user:
            user["inventory"] = []

        user["inventory"].append(item)
        user["money"] += GAIN_ARGENT[rarity]
        user["xp"] += 5

        users = load_users()
        users[str(ctx.author.id)] = user
        save_users(users)

        await ctx.send(
            f" {ctx.author.mention}, tu as reçu **{name}** "
            f"({rarity}) et gagné **{GAIN_ARGENT[rarity]} pièces**."
        )

    @commands.command(name="inventaire")
    async def inventaire(self, ctx: commands.Context):
        """Affiche l'inventaire du joueur."""
        user = self._get_user(ctx.author.id)

        if not user.get("inventory"):
            await ctx.send(" Ton inventaire est vide.")
            return

        description = ""
        for obj in user["inventory"]:
            description += f"• `{obj['id']}` - {obj['name']} ({obj['rarity']})\n"

        embed = discord.Embed(
            title=f"Inventaire de {ctx.author.display_name}",
            description=description,
        )
        await ctx.send(embed=embed)

    @commands.command(name="vendre")
    async def vendre(self, ctx: commands.Context, item_id: str, prix: int):
        """Met un objet en vente sur le marché."""
        users = load_users()
        user = self._get_user(ctx.author.id)

        if "inventory" not in user:
            user["inventory"] = []

        item = next((i for i in user["inventory"] if i["id"] == item_id), None)
        if not item:
            await ctx.send(" Objet introuvable dans ton inventaire.")
            return

        user["inventory"].remove(item)
        users[str(ctx.author.id)] = user
        save_users(users)

        _ensure_market()
        market = json.loads(MARKET_FILE.read_text(encoding="utf-8"))
        market.append({"seller": ctx.author.id, "item": item, "price": prix})
        MARKET_FILE.write_text(json.dumps(market, indent=4), encoding="utf-8")

        await ctx.send(
            f" **{item['name']}** mis en vente pour **{prix} pièces**."
        )

    @commands.command(name="marche")
    async def marche(self, ctx: commands.Context):
        """Affiche le marché."""
        _ensure_market()
        market = json.loads(MARKET_FILE.read_text(encoding="utf-8"))

        if not market:
            await ctx.send(" Le marché est vide.")
            return

        description = ""
        for i, offer in enumerate(market):
            obj = offer["item"]
            description += (
                f"{i} - {obj['name']} ({obj['rarity']}) → {offer['price']} pièces\n"
            )

        embed = discord.Embed(title="Marché", description=description)
        await ctx.send(embed=embed)

    @commands.command(name="acheter")
    async def acheter(self, ctx: commands.Context, index: int):
        """Achète un objet sur le marché."""
        users = load_users()
        buyer = self._get_user(ctx.author.id)

        _ensure_market()
        market = json.loads(MARKET_FILE.read_text(encoding="utf-8"))

        if index < 0 or index >= len(market):
            await ctx.send("Index invalide.")
            return

        offer = market[index]
        price = offer["price"]
        seller_id = str(offer["seller"])

        if buyer["money"] < price:
            await ctx.send(" Tu n'as pas assez de pièces.")
            return

        buyer["money"] -= price
        buyer["inventory"].append(offer["item"])

        seller = users.get(seller_id, {"money": 0})
        seller["money"] = seller.get("money", 0) + price
        users[seller_id] = seller

        market.pop(index)
        users[str(ctx.author.id)] = buyer
        save_users(users)
        MARKET_FILE.write_text(json.dumps(market, indent=4), encoding="utf-8")

        await ctx.send(" Achat effectué avec succès.")


async def setup(bot: commands.Bot):
    await bot.add_cog(Collections(bot))
