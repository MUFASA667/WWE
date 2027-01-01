import asyncio
import logging
import os

import discord
from discord.ext import commands

from config import Config
from database.db import Database
from cogs.career import Career
from cogs.roster import Roster
from cogs.admin import Admin

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("wwe_universe")


class WWEUniverseBot(commands.Bot):
    def __init__(self, config: Config):
        intents = discord.Intents.default()
        super().__init__(command_prefix="!", intents=intents)
        self.config = config
        self.db = Database(config.database_path)

    async def setup_hook(self):
        await self.db.initialize()
        await self.add_cog(Career(self))
        await self.add_cog(Roster(self))
        await self.add_cog(Admin(self))
        if self.config.sync_guild_id:
            guild = discord.Object(id=self.config.sync_guild_id)
            self.tree.copy_global_to(guild=guild)
            await self.tree.sync(guild=guild)
            log.info("Synced commands to test guild %s", self.config.sync_guild_id)
        else:
            await self.tree.sync()
            log.info("Synced global application commands")

    async def close(self):
        await self.db.close()
        await super().close()


def main():
    config = Config.from_env()
    if not config.token:
        raise RuntimeError("DISCORD_TOKEN is missing. Copy .env.example to .env and set your bot token.")
    bot = WWEUniverseBot(config)
    bot.run(config.token)


if __name__ == "__main__":
    main()
