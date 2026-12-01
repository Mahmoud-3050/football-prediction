---
name: football-match-prediction-card
description: Turns quantitative football model outputs (xG/Lambda, 1X2, Double Chance, Over/Under, BTTS, half-time probabilities, Team Strength Ratios) into one coherent match prediction card using live web research and a 10-point tactical override protocol (v3.4, unified core skill with League Calibration Profile, pre-blend 1X2 resolution gate, conservative market probability anchor, diagnostic form-gap DC hedge, tightened contested-draw gate, HT Draw Margin Guard, >=62% Over 2.5 on 3-goal cards, and calibrated 2:0 upgrade), and exports an ultra-concise Arabic/English Markdown file with the decisive lineup caveat. Use whenever the user pastes match model numbers, asks to research a fixture (injuries, lineups, fatigue, odds) to refine a prediction, or asks for a prediction card or a match prediction .md file, even if they do not name the skill. Not for writing or debugging the code of a prediction system.
---

# Football Match Prediction Card (v3.5)

> `v3.5` changes (from the Fulham-Bournemouth audit): odds quality filter + neutral market when top-two gap `< 3pp`; lineup sanity check; single-trigger fallback discipline. Block B changed only in `mkt_pick` neutrality. Not yet backtested; validate before relying on it.

Combine a static model with current match news into the most probable card that is internally consistent: Match Outcome (plus Double Chance hedge when fragile, contested, or form-gapped), Full-Time Score, Half-Time Winner, Total Goals.

## League Calibration Profile (`v3.4`)

Use **one unified skill** across all leagues; only calibrate `PHI` (`draw_boost`) and `MKT_BLEND` (conservative 1X2 probability anchor toward de-margined pre-match odds) per league:

| League | Engine Config | `PHI` | `MKT_BLEND` | Notes |
| :--- | :--- | :---: | :---: | :--- |
| **Premier League (`PL`)** | `pl-v6` | `1.06` | `0.25` | Raise to `0.30` once official closing odds are in `match_odds` |
| **La Liga (`PD`)** | `pd-v5` | `1.00` | `0.35` | Official closing odds available in `football.db` |
| **Other leagues** | Any | `None` (fitted) | `0.25` | Set `MKT_BLEND = 0.0` if no pre-match market odds are retrieved |

## Ground rules

- Use only numbers the user gave, numbers you retrieved, or numbers you computed. Mark anything missing as unavailable; never fill it from memory, because squads and form go stale quickly.
- Confirm the fixture, date and kickoff time first. If the match has started or finished, say so and stop instead of issuing a pre-match card.
- If web search is unavailable, say so and label the card "model only".
- A card is an estimate, not betting advice.

## Step 1: Model audit

- **Profile:** total xG against league average (tempo), dominance or parity, share of the top 5 exact scores.
- **Signal strength:** name the most reliable and the most fragile market across 1X2, Double Chance, O/U 1.5 / 2.5 / 3.5, BTTS and half-time.
- **Shrinkage & Form-Gap check:** do not assume ratios shrink toward the league average (1.0); the prior may be team-specific. If shrinkage strength `k` is known, run block A below to infer each prior from `shrunk = (n*raw + k*prior)/(n+k)`. Label the priors as inferred. Then see whether the 1X2 pick or totals move at half and double `k`.
  - **Form-Gap Flag (`v3.4`):** If the model favourite trails the opponent by `>= 8` league places (using strictly pre-match standings) OR recent rolling xG (last 6–8 matches) diverges from the model's xG by `> 0.35`, flag a **Regime/Form Mismatch** (`form_gap_flag = True`). Do **not** automatically shift `dlh`/`dla` by `(k/2 - k)`; keep Block A's `k/2` check purely diagnostic without distorting xG, and automatically activate `DC Hedge` (`1X`/`X2`) on the card with a warning. Raw ratios (`k = 0`) remain an extreme sensitivity case, never the "true" value. If `k` or raw values are missing, say the check cannot be run.

```python
# Block A: implied priors and k sensitivity
L_home, L_away, k = 1.572, 1.151, 12.0
R = {  # name: (raw, shrunk, n)
    "attack_home": (0.459, 0.732, 3.79), "defence_home": (0.713, 0.946, 3.79),
    "attack_away": (0.978, 1.140, 3.79), "defence_away": (0.963, 0.962, 3.79)}
prior = {x: (sh - n/(n+k)*raw) / (1 - n/(n+k)) for x, (raw, sh, n) in R.items()}
print("priors", {x: round(v, 3) for x, v in prior.items()})
for kk in (0, k/2, k, 2*k):
    v = {x: (n*raw + kk*prior[x]) / (n+kk) for x, (raw, sh, n) in R.items()}
    print("k", kk, "xG", round(L_home*v["attack_home"]*v["defence_away"], 3),
          round(L_away*v["attack_away"]*v["defence_home"], 3))
```

Feed each xG pair into block B (as base values, no adjustments) to compare 1X2 and totals. Confirm that a defence ratio above 1 means "concedes more", and report any gap above 1% between the xG rebuilt at `k` and the model's xG.

## Step 2: Reproduce the model first

Before any tactical change, rebuild the model's own full-time numbers from its xG. An "independent" label does not guarantee plain Poisson: engines may inflate draws. Block B fits one draw multiplier `phi` from the reported 1X2 (or uses `PHI` if you set it), then compares Home, Away, Under 2.5, Under 3.5 and BTTS Yes against the report.

- All gaps within 0.5 points: the model is reproduced. State `phi` (1.00 means none), calling it a fit and not proof of the engine's code. If earlier matches from the same model gave a stable `phi` (for example about 1.06), set `PHI` to it: the 1X2 then becomes a real test instead of being matched by construction.
- Any gap larger: say the model was not reproduced, name the failing markets, and treat exact scores as approximate.

Either way, final probabilities are `reported + (adjusted calculation - base calculation)`, so unchanged inputs return the model's own figures. Check half-time figures separately against Poisson on the HT xG, without assuming the same `phi`.

## Step 3: Web research

Use only sources dated strictly before kickoff; ignore match reports or live blogs, which leak the result (especially critical in backtests to avoid lookahead bias). Search for the following:

- Standings, last 5-10 matches, home/away splits, head-to-head.
- Confirmed injuries, suspensions, fitness doubts, and **partial-fitness / post-illness returns** (goalkeeper, centre-backs, holding midfielder, main striker, primary creator first).
- Midweek cup or continental fatigue, travel, rest-day gap (flag `< 72h` turnaround after away travel).
- **Managerial/tactical regime:** new manager in first 1–3 matches, system/formation switch, or active club/fan-protest crisis.
- Predicted lineups, formations, and pre-match 1X2 odds from at least one named bookmaker or aggregator (try two sources before giving up). Remove the margin by dividing each implied probability by their sum. **Odds quality filter (`v3.5`):** use only standard 90-minute 1X2 prices; discard "Enhanced"/boosted prices and early-payout markets (2Up&Win etc.); accept a book only if its overround is between `1.03` and `1.10`; verify every fractional-to-decimal conversion; if one book quotes conflicting prices, say so. A market whose top two outcomes differ by `< 3pp` is **neutral** (no favourite) and neither challenges nor backs a pick. **Lineup sanity (`v3.5`):** reject any "predicted lineup" that includes a player listed as injured/suspended in the same research; mark it stale and do not name players from it as trigger conditions. If no odds are found, say so: the full flip gate is then untestable and only the contested escapes may warn of a trap.

Separate confirmed news from rumour. If sources conflict, say so.

## Step 4: 10-point tactical override

Mark each point as triggered, not triggered or unknown. A trigger needs a retrieved fact.

1. **Enforced disruption & partial fitness:** 2+ key defenders or attackers missing, or midfielders out of position, outweighs historical ratios. If a key creator/striker is cleared to start right after illness/injury, apply a partial penalty (`-0.05` to `-0.10` xG) rather than treating fitness as binary 0/1.
2. **Rotation shock (`v3.4`):** benched scorers or creators lower first-half xG and raise 0-0 and Under. **Do NOT apply pre-match `dlh`/`dla` deductions for unconfirmed or speculative rotation rumours alone**; place rotation risk into the **Official Lineup Trigger (~1h pre-kickoff)** fallback card, and apply pre-match xG changes only when confirmed absences (`1`), `<72h` European away fatigue (`5`), new manager (`9`), or club crisis (`10`) are documented.
3. **Matchup exploits:** chronic weakness (set pieces, aerials, high line, transition defence) meets the opponent's main weapon.
4. **Set pieces and penalties:** box-foul tendency; elite takers available or not.
5. **Second-half collapse, fatigue & bench:** concessions after 60-75 minutes, thin bench, or **European away turnaround (`< 72h` rest + travel)**: apply `-0.10` to `-0.15` to the fatigued team's attack xG and `+0.10` to the opponent's attack xG.
6. **Game-state cascade:** a desperate home side or title contender trailing after 75 minutes opens counters (1-2 becoming 1-3 or 2-2).
7. **First-half erosion:** cautious derby or scoreless first halves lean to HT Draw; conversely, dominant early-scoring favourites facing slow starters raise `sh` (first-half share).
8. **1X2 flip & balanced contested resolution gate (`v3.4`):** compute `final_pre_blend` (`rep + adj - base`) **before** applying `MKT_BLEND`, and resolve the 1X2 flip/contested gate strictly on `final_pre_blend` (so `MKT_BLEND` never pulls a match into `< 10pp` into a false Draw):
   - **Full Flip (`flipped`):** All three (`new_pick` from `final_pre_blend`, de-margined `market`, confirmed `news`) agree on the same new outcome.
   - **Contested Flip (`contested-flip`):** Two of the three agree on the same challenger while the third does not back `model_pick` (`market == news != model_pick`, or `market == new_pick != model_pick` with `news != model_pick`, or `new_pick == news != model_pick` when `market` is unavailable or does not back `model_pick`).
   - **Contested Draw Escape (`contested-draw`, `v3.4`):** Otherwise, if `model_pick` is challenged without a 2-of-3 consensus, **`final_pre_blend["Draw"] >= 29%`**, `|final_pre_blend["Home"] - final_pre_blend["Away"]| < 10pp`, **AND** either `market` is unavailable or the market itself is tight (`|market["Home"] - market["Away"]| < 8pp`), pivot to `Draw` (`1 : 1` / `0 : 0`). Otherwise—including whenever the market has a clear winner (`>= 8pp` spread) or `final_pre_blend["Draw"] < 29%`—keep `model_pick` under `contested (kept model)` with its automatic `DC Hedge`.
   - **Otherwise:** Keep `model_pick` and label it `contested (kept model)` if any challenger exists, `model pick (gate untested)` if `market` or `news` is neutral/unavailable (report separately from 3-way aligned `model pick` with an explicit untested-gate warning), or `model pick` if all three align. Raw ratios do not vote.
   - **Post-Gate Calibration & Double Chance Hedge (`v3.4`):** After resolving `(outcome, status)` on `final_pre_blend`, apply `MKT_BLEND` (`PL: 0.25` or `0.30` with closing DB odds, `PD: 0.35`, others `0.25`) to produce calibrated `final` 1X2 probabilities. Whenever `final[outcome] < 45%` **OR** `status == "contested (kept model)"` **OR** `form_gap_flag` is True, pair the pick with a Double Chance hedge (`1X` for Home/Draw lean, `X2` for Away/Draw lean) in the reply and optionally in the card.
9. **Manager / system change (`v3.2`):** In a new manager's first 1–3 matches—especially when switching formation (e.g., back-four to back-three)—do not assume a "new manager bounce". Add `+0.10` to `+0.20` xG to the opponent's attack for structural/defensive instability. **Exception:** if the new manager plays away in a compact low block (`5-3-2` / low-block defensive setup) against a sterile-possession host, cap the opponent attack boost at `+0.05` and do not push the favourite above market odds.
10. **Club crisis & eroded home advantage (v3):** If the home side is in the relegation zone (or an active winless crisis) alongside stadium/fan protests, zero out implicit home advantage (`-0.10` to `-0.15` home attack xG or `+0.10` away attack xG).

**Adjustment discipline (anti-deflation rule):**
- Fix and state `dlh`/`dla` before looking at the resulting card, and keep combined changes modest (usually within `±0.35` xG per team unless multiple confirmed shocks stack).
- **Total-Neutral Shift (`v3.2`):** When team news reflects a competitive asymmetry between the two sides without a clear tactical signal for a closed, low-tempo match, shift `dlh`/`dla` symmetrically (e.g., `+0.05 / -0.05`) instead of applying a one-sided negative deduction (`-0.10 / 0.00`) that artificially deflates total goals (`O/U 2.5`).
- **Avoid routine double-deflation:** Do NOT apply negative `dlh` and `dla` to both sides simultaneously for routine, long-term, or bench absences already priced into the model's recent rolling sample.
- **Shock exemptions (v3):** **European away turnaround (`< 72h` rest + travel)**, **new manager tactical instability (Point 9)**, and **active relegation/protest crisis (Point 10)** are *new material shocks* and are explicitly exempt from the routine double-deflation ban.
- Market odds often already price in team news, so do not count one absence twice in xG.

## Step 5: Build the card

Choose in this order. The single likeliest score is often `1:1` even when one side is a clear 1X2 favourite, so picking the score first would wrongly force a Draw—unless the Contested Draw Escape in point 8 triggers.

1. **Match Outcome:** resolved by Step 4 point 8 (`model pick`, `model pick (gate untested)`, `flipped`, `contested-flip`, `contested-draw`, or `contested (kept model)`). Note Double Chance (`1X`/`X2`) if `final[outcome] < 45%` or `status == "contested (kept model)"` or `form_gap_flag`.
2. **Full-Time Score:** likeliest exact score *within that outcome*, with one empirical calibration:
   - **Dominant Win Upgrade (`1:0 -> 2:0` / `0:1 -> 0:2`, `v3.3`):** Because Poisson ranks `1:0` above `2:0` whenever winner $\lambda < 2.0$, strong favourites get compressed into `1:0` and `HT: Draw`. If `outcome` is `Home` (or `Away`), the raw pick is `1:0` (`0:1`), winner adjusted $\lambda \ge 1.65$, xG margin $\ge 0.60$, opponent adjusted $\lambda \le 1.05$, and `P(2:0) >= 0.82 * P(1:0)`, upgrade the score to **`2:0`** (or **`0:2`**). *(Note: the earlier `2:1/1:2 BTTS upgrade` was removed in `v3.3` after scoring `0/7` in the 100-match backtest.)*
3. **Half-Time Winner (`v3.4`):** likeliest half-time result *given that score*, using team-specific first-half shares (`sh`, `sa`). Upgrading dominant wins to `2:0`/`0:2` naturally shifts HT from forced `Draw` to the favourite. **HT Draw Margin Guard (`v3.4`):** after computing the conditional `ht` distribution and `half = max(O, key=ht.get)`, if `half != "Draw"` and `ht["Draw"] > 0` and `(ht[half] - ht["Draw"]) < 10pp`, set `half = "Draw"`.
4. **Total Goals (`v3.4`):** must fit the score (preserve the high-performing `Under 3.5` anchor):
   - `0-2` goals: `Under 2.5` if its probability is at least `55%`, otherwise `Under 3.5`.
   - `3` goals: `Over 2.5` only if `(1 - u25) >= 62%` (`Over 2.5 >= 62%`), otherwise `Under 3.5`.
   - `4+` goals: `Over 2.5`.

```python
# Block B (v3.4): reproduce, adjust, pre-blend gate, blend market anchor, build calibrated card
from math import exp, factorial, comb
lh, la = 1.1141, 1.2337          # model xG
dlh, dla = 0.0, 0.0              # material tactical/regime/fatigue adjustments (1, 5, 9, 10 only)
rep = {"Home": .325, "Draw": .292, "Away": .383,   # required
       "U25": .587, "U35": .790, "BTTS": .479}     # omit any not reported
market = None                    # de-margined {"Home":..,"Draw":..,"Away":..}
news = None                      # outcome confirmed team news supports ("Home"/"Draw"/"Away"), or None
form_gap_flag = False            # True if Regime/Form Mismatch flagged in Step 1 (auto DC hedge only)
PHI = None                       # fixed draw multiplier from League Calibration Profile (e.g. PL=1.06, PD=1.00), else fitted
MKT_BLEND = 0.25                 # conservative 1X2 market anchor weight (PL=0.25/0.30, PD=0.35; ignored if market is None)
sh = sa = 0.418                  # first-half share: HT xG / FT xG (else assume 0.45)

O = ("Home", "Draw", "Away")
res = lambda h, a: "Home" if h > a else "Away" if a > h else "Draw"
pois = lambda k, l: exp(-l) * l**k / factorial(k)
def grid(x, y, phi=1.0):
    g = {(h, a): pois(h, x) * pois(a, y) * (phi if h == a else 1)
         for h in range(13) for a in range(13)}
    t = sum(g.values())
    return {s: v / t for s, v in g.items()}
def markets(g):
    f = lambda c: sum(v for (h, a), v in g.items() if c(h, a))
    return {"Home": f(lambda h, a: h > a), "Draw": f(lambda h, a: h == a),
            "Away": f(lambda h, a: h < a), "U25": f(lambda h, a: h + a < 3),
            "U35": f(lambda h, a: h + a < 4), "BTTS": f(lambda h, a: h > 0 and a > 0)}

d, D = markets(grid(lh, la))["Draw"], rep["Draw"]
phi = PHI or D * (1 - d) / (d * (1 - D))
base = markets(grid(lh, la, phi))
gaps = {m: round(100 * (base[m] - rep[m]), 2) for m in rep if m != "Draw"}
print("phi", round(phi, 3), "gaps", gaps,
      "reproduced" if all(abs(v) <= .5 for v in gaps.values()) else "NOT reproduced")

lh_adj, la_adj = max(0.05, lh + dlh), max(0.05, la + dla)
g = grid(lh_adj, la_adj, phi)
adj = markets(g)
final_pre_blend = {m: min(1, max(0, rep.get(m, base[m]) + adj[m] - base[m])) for m in base}

model_pick = max(O, key=rep.get)
new_pick = max(O, key=final_pre_blend.get)
_ms = sorted(O, key=lambda o: -market[o]) if market else None
# v3.5: market with top-two gap < 3pp has no real favourite -> neutral (cannot challenge or back a pick)
mkt_pick = _ms[0] if _ms and (market[_ms[0]] - market[_ms[1]]) >= 0.03 else None
challengers = {p for p in (new_pick, mkt_pick, news) if p and p != model_pick}

flip_3 = new_pick != model_pick and new_pick == mkt_pick == news
mkt_news_flip = bool(mkt_pick and news and mkt_pick == news and mkt_pick != model_pick)
mkt_adj_flip = bool(mkt_pick and new_pick == mkt_pick and new_pick != model_pick and news != model_pick)
adj_news_flip = bool(not mkt_pick and news and new_pick == news and new_pick != model_pick)

tight_1x2 = abs(final_pre_blend["Home"] - final_pre_blend["Away"]) < 0.10
mkt_tight = (not market) or abs(market["Home"] - market["Away"]) < 0.08
draw_escape = bool(challengers and not (flip_3 or mkt_news_flip or mkt_adj_flip or adj_news_flip)
                   and final_pre_blend["Draw"] >= 0.29 and tight_1x2 and mkt_tight)

if flip_3:
    outcome, status = new_pick, "flipped (3/3)"
elif mkt_news_flip:
    outcome, status = mkt_pick, "contested-flip (market+news)"
elif mkt_adj_flip:
    outcome, status = new_pick, "contested-flip (market+adj)"
elif adj_news_flip:
    outcome, status = new_pick, "contested-flip (adj+news)"
elif draw_escape:
    outcome, status = "Draw", "contested-draw"
elif challengers:
    outcome, status = model_pick, "contested (kept model)"
elif not mkt_pick or not news:
    outcome, status = model_pick, "model pick (gate untested)"
else:
    outcome, status = model_pick, "model pick"

final = dict(final_pre_blend)
if market and MKT_BLEND > 0:
    blended = {k: (1 - MKT_BLEND) * final[k] + MKT_BLEND * market[k] for k in O}
    s_b = sum(blended.values())
    for k in O:
        final[k] = blended[k] / s_b

dc_hedge = None
if final[outcome] < 0.45 or status == "contested (kept model)" or form_gap_flag:
    dc_hedge = "1X" if outcome == "Home" else "X2" if outcome == "Away" else ("1X" if final["Home"] >= final["Away"] else "X2")

h, a = max((s for s in g if res(*s) == outcome), key=g.get)
upgrade_tag = ""
if outcome == "Home" and (h, a) == (1, 0):
    if lh_adj >= 1.65 and (lh_adj - la_adj) >= 0.60 and la_adj <= 1.05 and g[(2, 0)] >= g[(1, 0)] * 0.82:
        h, a, upgrade_tag = 2, 0, " [2:0 upgrade]"
elif outcome == "Away" and (h, a) == (0, 1):
    if la_adj >= 1.65 and (la_adj - lh_adj) >= 0.60 and lh_adj <= 1.05 and g[(0, 2)] >= g[(0, 1)] * 0.82:
        h, a, upgrade_tag = 0, 2, " [0:2 upgrade]"

ht = dict.fromkeys(O, 0.0)
for i in range(h + 1):
    for j in range(a + 1):
        ht[res(i, j)] += (comb(h, i) * sh**i * (1 - sh)**(h - i)
                          * comb(a, j) * sa**j * (1 - sa)**(a - j))
half = max(O, key=ht.get)
if half != "Draw" and ht["Draw"] > 0 and (ht[half] - ht["Draw"]) < 0.10:
    half = "Draw"

n = h + a
u25, u35 = final["U25"], final["U35"]
total = ("Under 2.5" if u25 >= .55 else "Under 3.5") if n < 3 else \
        ("Over 2.5" if (1 - u25) >= .62 else "Under 3.5") if n == 3 else "Over 2.5"

dc_note = f" [DC hedge: {dc_hedge}]" if dc_hedge else ""
print(outcome + dc_note, f"({status})", f"{h} : {a}" + upgrade_tag, half, total)
print({m: round(v, 3) for m, v in final.items()})
print("exact score", round(g[h, a], 3), "score + HT", round(g[h, a] * ht[half], 3))
print("top 3 scores", [(s, round(v, 3)) for s, v in sorted(g.items(), key=lambda x: -x[1])[:3]])
print("total lines: Under 2.5", round(u25, 3), "| Under 3.5", round(u35, 3))
```

**Pre-kickoff trigger & adverse fallback (v3):** rank potential triggers by **largest xG impact** (system/tactical matchup, fatigue, or fitness) rather than defaulting to a single star player. Name the one official-lineup check (about 1 hour before kickoff) that matters most, and build the fallback card by rerunning the same steps with that single condition flipped. **Fallback discipline (`v3.5`):** (a) exactly one trigger per fallback, never two stacked; (b) do not reverse physical facts already documented (European fatigue, red-card minutes, confirmed absences) - only the trigger's own `dlh`/`dla` changes; (c) set `news` from the trigger's own evidence, not by hand to manufacture a flip; (d) if the single trigger does not change the outcome, say so and report the changed probabilities (and DC hedge) instead of inventing a flipped card. Also do not net a long-term absence already priced into the model's sample against a fresh-shock adjustment. **Adverse direction rule:** if the primary card backs a Home win, ensure the fallback card evaluates the adverse direction (Draw or Away) rather than locking into a single narrow outcome.

**Coherence check, both cards:** outcome matches score; total fits score; half-time result is reachable from the score (a team with 0 full-time goals cannot lead at half-time; `0 : 0` forces Draw). Scores are always written `Home : Away`.

## Step 6: Reply and file

In the reply, give briefly: the audit verdict (including any Form-Gap Flag), whether the model was reproduced, the pick status (`model pick`, `model pick (gate untested)`, `flipped`, `contested-flip`, `contested-draw`, or `contested (kept model)`), triggered overrides with sources, the card (noting if the `2:0`/`0:2` upgrade, `HT Draw Margin Guard`, or a `< 45%` / `contested` / `form-gap` Double Chance hedge applied), its top 3 exact scores, both total lines (`Under 2.5` and `Under 3.5` probabilities), and its honest odds (`1X2` probability, exact-score probability, joint score + HT). All four picks together are far less likely than any one of them.

When a file is requested, save `home_away_prediction.md` (real team names, lowercase ASCII, underscores), under 15 lines, using exactly this structure with no extra prose. Keep field names and values in English and write the two conditions in Arabic. Use the user's local kickoff time.

```markdown
# Team A vs Team B (Date - Local Time)

## التوليفة الأقرب للحدوث
* **Match Outcome:** [Home / Draw / Away] [(DC: 1X / X2 if <45% / contested / form-gap)]
* **Full-Time Score:** [X : Y]
* **Half-Time Winner:** [Home / Draw / Away]
* **Total Goals:** [Under 3.5 / Over 2.5 / Under 2.5]

## ملاحظة حاسمة تغير التوقعات (التشكيل الرسمي)
* **السيناريو الأساسي:** [condition confirming the primary card]
* **البديل المباشر:** [lineup or tactical trigger] يحوّل التوليفة إلى: **[Outcome]** | **[X : Y]** | **HT: [Winner]** | **[Total Goals]**
```

## Post-Match Calibration Log (v3)

After a match finishes, log: pre-match xG, de-margined market odds, predicted card, actual score, and actual post-match xG. Evaluate probability calibration (Brier / log-loss) rather than binary hit/miss alone, separate finishing variance from xG/analytical error, and recalibrate `phi`, `k`, and home-advantage priors every 15–20 matches.
