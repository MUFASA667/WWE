from dataclasses import dataclass
import os
from dotenv import load_dotenv


@dataclass(frozen=True)
class Config:
    token: str
    database_path: str
    sync_guild_id: int | None

    @classmethod
    def from_env(cls):
        load_dotenv()
        guild = os.getenv("SYNC_GUILD_ID", "").strip()
        return cls(
            token=os.getenv("DISCORD_TOKEN", "").strip(),
            database_path=os.getenv("DATABASE_PATH", "data/wwe_universe.db"),
            sync_guild_id=int(guild) if guild else None,
        )
