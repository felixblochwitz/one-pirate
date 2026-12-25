# One Pirate

One Pirate is a 5×3 Stake Engine slot with 243 ways to win and no cascades.
See the [decision log](docs/decisions.md) for the reasoning behind the game rules, artwork and implementation.

- `math/` – Math SDK (Python 3.12, Rust optimizer). Game: `math/games/one_pirate/`, using the SDK's `Ways` evaluator.
- `web/` – Web SDK (Svelte 5, PixiJS, pnpm + turbo). App: `web/apps/one-pirate/` (based on the SDK's `lines` sample).

## Setup

Needs uv, Node 22.16 (pinned in `mise.toml`; Node 25 hangs the build), pnpm 10.5.0, Rust (cargo). Then `make setup`.

## Workflow

1. Edit game logic in `math/games/one_pirate/` (`game_config.py`, `gamestate.py`, `reels/`, ...).
2. `make sims` – simulates books, optimises lookup tables to the target RTP, writes a stat sheet and runs the format checks (toggle steps via `run_conditions` in `run.py`).
3. `make play` – starts the local mock RGS (`tools/mock_rgs.py`, port 3010) and the dev server, then open
   http://localhost:3001/?sessionID=local&rgs_url=localhost:3010&lang=en&currency=USD
   The mock draws outcomes from `library/publish_files`, weighted by the lookup tables. Restart it after `make sims`.
   For this, `web/packages/rgs-fetcher` uses `http` for `localhost` RGS URLs (everything else stays `https`).
   `make web-dev` alone needs a real RGS session from the studio.
4. `make package` – builds the frontend and collects everything into `dist/`:
   - `dist/math/` -> upload as math files in studio (`index.json`, `books_*.jsonl.zst`, `lookUpTable_*.csv`)
   - `dist/frontend/` -> upload the whole folder as front end in studio

Then in the studio: `Files` -> import, `Publish Game` -> Front End / Math.
