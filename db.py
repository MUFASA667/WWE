import os
import aiosqlite


SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS wrestlers (
    wrestler_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL COLLATE NOCASE UNIQUE,
    nickname TEXT NOT NULL DEFAULT '',
    rarity TEXT NOT NULL DEFAULT 'Common',
    overall INTEGER NOT NULL DEFAULT 60 CHECK(overall BETWEEN 1 AND 100),
    description TEXT NOT NULL DEFAULT '',
    image_url TEXT NOT NULL DEFAULT '',
    is_active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS cosmetics (
    cosmetic_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL COLLATE NOCASE UNIQUE,
    category TEXT NOT NULL DEFAULT 'Entrance',
    rarity TEXT NOT NULL DEFAULT 'Common',
    price INTEGER NOT NULL DEFAULT 0 CHECK(price >= 0),
    description TEXT NOT NULL DEFAULT '',
    is_active INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS guild_players (
    guild_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    coins INTEGER NOT NULL DEFAULT 500 CHECK(coins >= 0),
    xp INTEGER NOT NULL DEFAULT 0 CHECK(xp >= 0),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (guild_id, user_id)
);

CREATE TABLE IF NOT EXISTS player_wrestlers (
    guild_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    wrestler_id INTEGER NOT NULL,
    unlocked_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (guild_id, user_id, wrestler_id),
    FOREIGN KEY (guild_id, user_id) REFERENCES guild_players(guild_id, user_id) ON DELETE CASCADE,
    FOREIGN KEY (wrestler_id) REFERENCES wrestlers(wrestler_id)
);

CREATE TABLE IF NOT EXISTS player_cosmetics (
    guild_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    cosmetic_id INTEGER NOT NULL,
    unlocked_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (guild_id, user_id, cosmetic_id),
    FOREIGN KEY (guild_id, user_id) REFERENCES guild_players(guild_id, user_id) ON DELETE CASCADE,
    FOREIGN KEY (cosmetic_id) REFERENCES cosmetics(cosmetic_id)
);

CREATE TABLE IF NOT EXISTS equipped_cosmetics (
    guild_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    category TEXT NOT NULL,
    cosmetic_id INTEGER NOT NULL,
    PRIMARY KEY (guild_id, user_id, category),
    FOREIGN KEY (guild_id, user_id, cosmetic_id) REFERENCES player_cosmetics(guild_id, user_id, cosmetic_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS guild_gms (
    guild_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    appointed_by INTEGER NOT NULL,
    appointed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (guild_id, user_id)
);

CREATE TABLE IF NOT EXISTS guild_settings (
    guild_id INTEGER PRIMARY KEY,
    currency_name TEXT NOT NULL DEFAULT 'WWE Coins',
    welcome_bonus INTEGER NOT NULL DEFAULT 500,
    daily_reward INTEGER NOT NULL DEFAULT 100
);

CREATE INDEX IF NOT EXISTS idx_player_wrestlers_owner ON player_wrestlers(guild_id, user_id);
CREATE INDEX IF NOT EXISTS idx_player_cosmetics_owner ON player_cosmetics(guild_id, user_id);
"""


class Database:
    def __init__(self, path: str):
        self.path = path
        self.conn = None

    async def initialize(self):
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        self.conn = await aiosqlite.connect(self.path)
        self.conn.row_factory = aiosqlite.Row
        await self.conn.execute("PRAGMA foreign_keys = ON")
        await self.conn.execute("PRAGMA journal_mode = WAL")
        await self.conn.executescript(SCHEMA)
        await self._seed_catalog()
        await self.conn.commit()

    async def _seed_catalog(self):
        count = await (await self.conn.execute("SELECT COUNT(*) FROM wrestlers")).fetchone()
        if count[0] == 0:
            starter = [
                ("The Iron Titan", "The Titan", "Common", 65, "A powerful all-rounder."),
                ("Blaze Carter", "The Blaze", "Uncommon", 72, "A fast, crowd-pleasing competitor."),
                ("Rex Valor", "The Main Event", "Rare", 80, "A confident technical superstar."),
                ("Nightfall", "The Phantom", "Epic", 87, "A mysterious high-impact competitor."),
                ("Atlas King", "The Unbreakable", "Legendary", 93, "An elite powerhouse."),
            ]
            await self.conn.executemany(
                "INSERT INTO wrestlers(name,nickname,rarity,overall,description) VALUES(?,?,?,?,?)",
                starter,
            )
        count = await (await self.conn.execute("SELECT COUNT(*) FROM cosmetics")).fetchone()
        if count[0] == 0:
            cosmetics = [
                ("Classic Entrance", "Entrance", "Common", 100, "A clean classic entrance theme card."),
                ("Red Pyro", "Entrance", "Rare", 500, "A red pyro entrance visual."),
                ("Gold Spotlight", "Entrance", "Epic", 900, "A gold spotlight entrance visual."),
                ("Champion Aura", "Profile", "Legendary", 1500, "A premium champion profile frame."),
            ]
            await self.conn.executemany(
                "INSERT INTO cosmetics(name,category,rarity,price,description) VALUES(?,?,?,?,?)",
                cosmetics,
            )

    async def execute(self, query, params=()):
        cur = await self.conn.execute(query, params)
        await self.conn.commit()
        return cur

    async def fetchone(self, query, params=()):
        cur = await self.conn.execute(query, params)
        return await cur.fetchone()

    async def fetchall(self, query, params=()):
        cur = await self.conn.execute(query, params)
        return await cur.fetchall()

    async def close(self):
        if self.conn:
            await self.conn.close()
