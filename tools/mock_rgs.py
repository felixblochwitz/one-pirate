"""Local mock of the Stake Engine RGS, serving outcomes from our own publish files.

Usage: python tools/mock_rgs.py [--game one_pirate] [--port 3010]
Then open the frontend with ?sessionID=local&rgs_url=localhost:3010&lang=en&currency=USD
"""

import argparse
import bisect
import csv
import io
import json
import random
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import zstandard

ROOT = Path(__file__).resolve().parent.parent
API = 1_000_000  # API amount 1_000_000 == 1 currency unit
BOOK = 100  # book payoutMultiplier 100 == 1x
BET_LEVELS = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1, 1.2, 1.4, 1.6, 1.8, 2, 2.5, 3, 3.5, 4, 5, 6, 7,
              8, 9, 10, 12, 14, 16, 18, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100, 150]


class Mode:
    def __init__(self, publish_dir: Path, cache_dir: Path, spec: dict):
        self.name = spec["name"]
        self.cost = float(spec["cost"])
        self.books_zst = publish_dir / spec["events"]
        self.lut = publish_dir / spec["weights"]
        self.cache = cache_dir / f"{self.name}.jsonl"
        self.ids, self.cum = [], []
        self.offsets = {}
        self._load()

    def _load(self):
        total = 0
        with open(self.lut, newline="") as f:
            for row in csv.reader(f):
                total += int(row[1])
                self.ids.append(int(row[0]))
                self.cum.append(total)

        if not self.cache.exists() or self.cache.stat().st_mtime < self.books_zst.stat().st_mtime:
            print(f"[mock-rgs] decompressing {self.books_zst.name} ...", flush=True)
            self.cache.parent.mkdir(parents=True, exist_ok=True)
            with open(self.books_zst, "rb") as src, open(self.cache, "wb") as dst:
                zstandard.ZstdDecompressor().copy_stream(src, dst)

        offset = 0
        with open(self.cache, "rb") as f:
            for line in f:
                book_id = int(line[line.index(b":") + 1: line.index(b",")])
                self.offsets[book_id] = offset
                offset += len(line)

    def draw(self) -> dict:
        book_id = self.ids[bisect.bisect_left(self.cum, random.randint(1, self.cum[-1]))]
        with open(self.cache, "rb") as f:
            f.seek(self.offsets[book_id])
            return json.loads(f.readline())


class State:
    def __init__(self, game: str, balance: float):
        publish_dir = ROOT / "math" / "games" / game / "library" / "publish_files"
        index = json.loads((publish_dir / "index.json").read_text())
        cache_dir = ROOT / ".cache" / "mock-rgs" / game
        self.modes = {spec["name"]: Mode(publish_dir, cache_dir, spec) for spec in index["modes"]}
        self.balance = int(balance * API)
        self.round = None
        self.bet_id = 0

    def balance_obj(self):
        return {"amount": self.balance, "currency": "USD"}


def make_handler(state: State):
    class Handler(BaseHTTPRequestHandler):
        def _send(self, status: int, body: dict | None = None):
            data = json.dumps(body or {}).encode()
            self.send_response(status)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Headers", "*")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def _error(self, code: str, message: str):
            self._send(400, {"error": code, "message": message})

        def do_OPTIONS(self):
            self._send(204)

        def do_POST(self):
            length = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(length) or b"{}")
            route = {
                "/wallet/authenticate": self.authenticate,
                "/wallet/balance": lambda b: self._send(200, {"balance": state.balance_obj()}),
                "/wallet/play": self.play,
                "/wallet/end-round": self.end_round,
                "/bet/event": self.event,
            }.get(self.path)
            if route is None:
                return self._error("ERR_UE", f"unknown endpoint {self.path}")
            route(body)

        def authenticate(self, _body):
            self._send(200, {
                "balance": state.balance_obj(),
                "config": {
                    "gameID": "local",
                    "minBet": int(BET_LEVELS[0] * API),
                    "maxBet": int(BET_LEVELS[-1] * API),
                    "stepBet": int(0.01 * API),
                    "defaultBetLevel": int(1 * API),
                    "betLevels": [int(level * API) for level in BET_LEVELS],
                    "betModes": {},
                    "jurisdiction": {key: False for key in (
                        "socialCasino", "disabledFullscreen", "disabledTurbo", "disabledSuperTurbo",
                        "disabledAutoplay", "disabledSlamstop", "disabledSpacebar", "disabledBuyFeature",
                        "displayNetPosition", "displayRTP", "displaySessionTimer")} | {"minimumRoundDuration": 0},
                },
                "round": state.round if state.round and state.round["active"] else None,
            })

        def play(self, body):
            mode = state.modes.get(str(body.get("mode", "")).lower())
            if mode is None:
                return self._error("ERR_VAL", f"unknown mode {body.get('mode')}")
            if state.round and state.round["active"]:
                return self._error("ERR_BE", "player already has an active bet")
            amount = int(body["amount"])
            cost = int(amount * mode.cost)
            if cost > state.balance:
                return self._error("ERR_IPB", "insufficient player balance")

            book = mode.draw()
            multiplier = book["payoutMultiplier"] / BOOK
            state.balance -= cost
            state.bet_id += 1
            state.round = {
                "betID": state.bet_id,
                "amount": amount,
                "payout": int(amount * multiplier),
                "payoutMultiplier": multiplier,
                "active": multiplier > 0,
                "mode": mode.name,
                "event": None,
                "state": book["events"],
            }
            print(f"[mock-rgs] bet {state.bet_id} {mode.name} book={book['id']} x{multiplier}", flush=True)
            self._send(200, {"balance": state.balance_obj(), "round": state.round})

        def end_round(self, _body):
            if state.round and state.round["active"]:
                state.balance += state.round["payout"]
                state.round["active"] = False
            self._send(200, {"balance": state.balance_obj()})

        def event(self, body):
            if state.round:
                state.round["event"] = body.get("event")
            self._send(200, {"event": body.get("event")})

        def log_message(self, *_args):
            pass

    return Handler


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--game", default="one_pirate")
    parser.add_argument("--port", type=int, default=3010)
    parser.add_argument("--balance", type=float, default=1000.0)
    args = parser.parse_args()

    state = State(args.game, args.balance)
    print(f"[mock-rgs] modes: {', '.join(state.modes)} – listening on http://localhost:{args.port}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", args.port), make_handler(state)).serve_forever()


if __name__ == "__main__":
    main()
