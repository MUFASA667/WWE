"""WWE Discord bot startup entrypoint.

This is a startup repair for the current repository, not the full number-wrestling game.
"""

import asyncio
import logging
import os
from pathlib import Path

import discord
from discord.ext import commands
from dotenv import load_dotenv

from db import Database

load_dotenv()
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("wwe")

DEFAULT_PREFIX = "."


def get_prefix(bot: commands.Bot, message: discord.Message):
    """Allow both the configured default prefix and a bot mention."""
    return commands.when_mentioned_or(DEFAULT_PREFIX)(bot, message)


class WWEBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        super().__init__(
            command_prefix=get_prefix,
            intents=intents,
            help_command=None,
            case_insensitive=True,
            allowed_mentions=discord.AllowedMentions(everyone=False, roles=False),
        )
        # Keep the SQLite file outside the auto-downloaded wwe_app folder.
        default_db = "/home/container/data/wwe.db" if Path("/home/container").is_dir() else "data/wwe.db"
        self.db = Database(os.getenv("DATABASE_PATH", default_db))

    async def setup_hook(self):
        await self.db.initialize()
        logger.info("Database initialized at %s", self.db.path)
        logger.info("WWE startup repair loaded. Gameplay modules are not yet implemented.")

    async def on_ready(self):
        logger.info("Logged in as %s (ID: %s)", self.user, self.user.id if self.user else "unknown")

    async def on_command_error(self, ctx: commands.Context, error: commands.CommandError):
        if isinstance(error, commands.CommandNotFound):
            return
        if isinstance(error, commands.MissingRequiredArgument):
            await ctx.reply("A required argument is missing. Use `.help` for available commands.", mention_author=False)
            return
        logger.error("Command error: %s", error, exc_info=(type(error), error, error.__traceback__))
        await ctx.reply("That command failed. Please try again later.", mention_author=False)

    async def close(self):
        try:
            await self.db.close()
        finally:
            await super().close()


bot = WWEBot()


@bot.command(name="ping")
async def ping(ctx: commands.Context):
    """Verify that the bot is responding."""
    await ctx.reply(f"WWE is online. Gateway latency: {bot.latency * 1000:.0f} ms.", mention_author=False)


@bot.command(name="help")
async def help_command(ctx: commands.Context):
    """Show only commands that are actually implemented."""
    embed = discord.Embed(
        title="WWE | Bot Status",
        description=(
            "The bot is online, but the new number-based wrestling game "
            "has not been implemented in this startup repair."
        ),
        color=discord.Color.from_rgb(196, 151, 55),
    )
    embed.add_field(name=".ping", value="Check whether the bot is online.", inline=False)
    embed.add_field(name=".help", value="Show this help message.", inline=False)
    embed.set_footer(text="Default prefix: . | Mentioning the bot also works")
    await ctx.reply(embed=embed, mention_author=False)


def main():
    token = os.getenv("DISCORD_TOKEN", "").strip()
    if not token:
        raise RuntimeError("DISCORD_TOKEN environment variable is missing")
    bot.run(token, log_handler=None)


if __name__ == "__main__":
    main()
