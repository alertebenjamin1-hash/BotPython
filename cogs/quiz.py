import discord
from discord.ext import commands

from storage import load_users, save_users


QUESTIONS = [
    {
        "question": "En Python, quel mot-clé permet de définir une fonction ?",
        "choices": ["func", "def", "function", "lambda"],
        "answer": 2,  # 1 = func, 2 = def, etc.
    },
    {
        "question": "Quel type représente une valeur vraie ou fausse ?",
        "choices": ["int", "str", "bool", "float"],
        "answer": 3,
    },
]


class Quiz(commands.Cog):
    """Cog pour un mini quiz basique."""

    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    def _add_quiz_point(self, user_id: int) -> None:
        users = load_users()
        key = str(user_id)
        user = users.get(key, {"messages": 0, "commands_used": 0, "xp": 0, "quiz_score": 0})

        if "quiz_score" not in user:
            user["quiz_score"] = 0

        user["quiz_score"] += 1
        user["commands_used"] += 1
        user["xp"] += 5

        users[key] = user
        save_users(users)

    @commands.command(name="quiz")
    async def quiz(self, ctx: commands.Context) -> None:
        """Pose une question de quiz simple."""
        users = load_users()
        key = str(ctx.author.id)
        user = users.get(key, {"messages": 0, "commands_used": 0, "xp": 0, "quiz_score": 0})

        user["commands_used"] += 1
        users[key] = user
        save_users(users)

        q = QUESTIONS[0]

        description = "\n".join(
            f"{index + 1}. {choice}" for index, choice in enumerate(q["choices"])
        )
        embed = discord.Embed(
            title="Quiz Python",
            description=q["question"],
        )
        embed.add_field(name="Réponses possibles", value=description, inline=False)
        embed.set_footer(text="Réponds avec un nombre entre 1 et 4.")

        await ctx.send(embed=embed)

        def check(m: discord.Message) -> bool:
            return (
                m.author == ctx.author
                and m.channel == ctx.channel
                and m.content.isdigit()
                and 1 <= int(m.content) <= 4
            )

        try:
            answer_msg = await self.bot.wait_for("message", timeout=20.0, check=check)
        except Exception:
            await ctx.send("Temps écoulé, aucune réponse valide.")
            return

        user_choice = int(answer_msg.content)
        correct_choice = q["answer"]

        if user_choice == correct_choice:
            self._add_quiz_point(ctx.author.id)
            await ctx.send(" Bonne réponse, bien joué !")
        else:
            await ctx.send(f" Mauvaise réponse. La bonne réponse était {correct_choice}.")


async def setup(bot: commands.Bot) -> None:
    """Point d'entrée requis par discord.py pour charger le cog."""
    await bot.add_cog(Quiz(bot))
