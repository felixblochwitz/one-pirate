# One Pirate decision log

Record choices that a future designer or developer might reasonably question. Add a numbered entry with the date, status, decision, rationale, consequences and relevant code or commit. If a choice changes, link the old entry to its replacement so the original reasoning stays visible.

## 001 — Use one transparent logo in both game views

**2026-12-25 · Accepted · `f33b012`**

Use the supplied One Pirate artwork on the loading screen and in the top-right corner during play. Both views use the same preloaded [transparent PNG](../web/apps/one-pirate/static/assets/sprites/one-pirate-logo.png).

The two views need different sizes but the same artwork. Trimming transparent margins lets each view position the visible logo directly. When replacing the logo, check both the centered loading view and the smaller in-game view on a narrow screen.

## 002 — Replace 20 fixed paylines with 243 ways

**2026-12-25 · Accepted · `47ede71`**

Keep five reels with three visible rows each. Matching symbols can occupy any row on at least three consecutive reels starting from the left. Pay only the longest match for each symbol. Each spin resolves once, without cascades.

This keeps the existing board while allowing every row combination to win. It also lets players count wins without learning 20 line patterns. For example, matching counts of 2, 2, 3, 1 and 2 give **24 winning ways**. The game highlights the contributing symbols together.

**Wilds and multipliers.** Wilds substitute for regular symbols on reels 2–5. The [SDK evaluator](../math/src/calculations/ways.py) starts with symbols from reel 1 and also collects wilds separately. Keeping wilds off reel 1 avoids counting them twice. Revisit this assumption before adding first-reel wilds. During free spins, wild multipliers multiply together on each affected way. The [game evaluator](../math/games/one_pirate/game_executables.py) reports the physical way count separately from the multiplied payout.

**Balance targets.** Target 96.70% RTP in base, enhanced and bonus-buy modes, high volatility, and a maximum round win of 5,000× the base bet. The [math configuration](../math/games/one_pirate/game_config.py) defines payouts and free-spin awards. Keep the [frontend configuration](../web/apps/one-pirate/src/game/config.ts) and [player guide](../web/apps/one-pirate/src/components/GameGuide.svelte) in sync when these change.

**Validation at adoption.** The optimized tables for 100,000 rounds per mode returned 96.70% weighted RTP in each mode. An independent payout check covered 31,444 boards, including 2,217 wins with multiple multiplying wilds. Re-run `make sims` after math changes; these results apply to the initial conversion.

## 003 — Set regular-symbol payouts before designing bonuses

**2026-12-25 · Implemented for playtesting**

Use five premium and six low symbols. Keep the per-way awards close to the proposed reference while designing wilds and bonus features iteratively. Each card rank is a distinct symbol even when its payouts match another rank's.

| Symbol | 3 reels | 4 reels | 5 reels |
| --- | ---: | ---: | ---: |
| H1 | 1× | 1.5× | 2.5× |
| H2 | 0.8× | 1× | 1.5× |
| H3 | 0.6× | 0.8× | 1× |
| H4 | 0.5× | 0.6× | 0.8× |
| H5 | 0.4× | 0.5× | 0.6× |
| L1–L4: A, K, Q, J | 0.3× | 0.4× | 0.5× |
| L5–L6: 10, 9 | 0.3× | 0.4× | 0.5× |

The pickaxe is now H5. The six low symbols use distinct card ranks. The 3- and 4-reel awards for 10 and 9 are provisional. A straw hat marks the scatter. Wild behavior, scatter awards and bonus mechanics remain prototype settings.

**Initial measurement.** In the optimized normal-spin table, regular wins contribute 59.93 percentage points and free spins contribute 36.77, for 96.70% total RTP. Free spins trigger about once per 200 rounds. These figures describe the weighted prototype, not unweighted reel probabilities.

Measure regular-spin payouts, including wins on triggering spins, separately from additional bonus payouts. Use the difference between the target RTP and regular-spin contribution to guide bonus design. If regular spins already exceed the target, revisit symbol frequencies, stacking or wild behavior first.
