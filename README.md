# WWE Discord Universe — Phase 1

A modular multi-server Discord game foundation built with Python, discord.py, SQLite and slash commands.

## Included in Phase 1
- Per-server player careers (coins and XP are isolated by Discord server).
- Shared wrestler and cosmetic catalogues.
- `/start`, `/profile`, `/daily`, `/roster`, `/collection`, `/cosmetics`.
- Administrator-appointed server GMs.
- GM/admin wrestler catalogue management.
- SQLite schema with foreign keys and WAL mode.

## Requirements
- Python 3.11 or newer (Python 3.13 is supported).
- A Discord application and bot token.
- Bot invited with `bot` and `applications.commands` scopes.
- No privileged message-content intent is needed.

## Windows setup
1. Install Python 3.11+.
2. Extract this project.
3. Open a terminal in the project folder.
4. Run:

```powershell
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

5. Edit `.env` and put your bot token in `DISCORD_TOKEN`.
6. Optional: put your test server ID in `SYNC_GUILD_ID` for faster command updates.
7. Start:

```powershell
python bot.py
```

## Termux setup
```bash
pkg update
pkg install python
cd ~/WWE_Discord_Universe_Phase1
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
nano .env
python bot.py
```

## Commands
- `/start` — create a career in the current server.
- `/profile [member]` — view a server-specific career.
- `/daily` — temporary Phase 1 test reward (no cooldown yet).
- `/roster` — browse shared wrestler catalogue.
- `/collection` — view unlocked wrestlers.
- `/cosmetics` — browse cosmetic catalogue.
- `/wwe_add_wrestler` — admin/GM adds a wrestler to the shared catalogue.
- `/wwe_appoint_gm` — administrator appoints a server GM.
- `/wwe_remove_gm` — administrator removes a server GM.

## Multi-server data model
The wrestler/cosmetic catalogue is shared across the bot. Player balances, XP, collections and GM appointments are keyed by `guild_id`, so progress in one server does not automatically carry into another server.

## Important Phase 1 notes
- Wrestler unlock/shop flows are intentionally not enabled yet; those are part of the collection and economy implementation.
- `/daily` is a temporary test reward and can be claimed repeatedly. Add cooldown enforcement before a public release.
- GM permissions are scoped to the server where the GM was appointed.
- The first version uses one SQLite database file. Run one bot process against that file. Do not run two instances against the same database.
- Back up `data/wwe_universe.db` before updates.
- Official WWE names, logos, likenesses, images, GIFs and music may require permission or licensing for public distribution. Use licensed or original assets.

## Next development phase
Phase 2 should add wrestler unlocks, collection browsing/pagination, a balanced shop, cosmetic purchases/equipping, daily reward cooldowns and audit logs. The battle engine should be developed after these data and economy rules are stable.
