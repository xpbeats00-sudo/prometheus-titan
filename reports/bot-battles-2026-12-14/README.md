# Bot battle report — 14 December 2026

Sixteen full 6v6 bots-vs-bots matches played headlessly on the ORPHEUS
server (Escort, Hybrid, Assault and Control; Easy, Medium and Hard). No game
client was involved, so nothing here was seen in game.

| File | What it holds |
|---|---|
| `matches.csv` | One row per match: map, mode, difficulty, winner, kills, objective progress, grade |
| `heroes.csv` | One row per hero, averaged over every game it played |
| `bots.csv` | One row per bot per match, with its score and grade |
| `matches/*.json` | The raw per-match reports from the simulation (per-bot telemetry, kill feed, objective timeline) |
| `matches/summary.json` | The harness's own aggregate of the raw reports |
| `grade.py` | The script that turns the raw reports into the three CSV files |

## Grading

Each bot scores out of 100: 40 for contribution to its role (damage per
minute; healing plus damage for supports), 30 for the share of its measurable
abilities that activated at least once, 15 for time near the objective, 15 for
reliability (no script faults, no environmental deaths, few stuck events). A
tank that does not lead its team loses 5. A ≥ 85, B ≥ 70, C ≥ 55, D ≥ 40,
F below. A match's grade is the average of its twelve bots, less 10 without a
winner. These thresholds were chosen for this report; they are not retail
values.

## Headline results

- Average bot score 73; 15 of 16 matches produced a winner; 20 of 192 bot
  appearances graded F.
- 144 of 192 appearances left at least one ability or ultimate unused
  (mostly ultimates, which rarely charged in a 5–10 minute match).
- Sombra flanked in 0 of 9 games; flankers overall in 2 of 25.
- Tanks led their team in 26 of 64 appearances.
- Known failures: Mercy heals nobody, D.Va underperforms, ally-targeted
  abilities (Projected Barrier, Repair Pack, Nano Boost) never start, Lúcio /
  Zenyatta / Brigitte show no healing, four Control maps strand bots in spawn.

Rerun with ORPHEUS's ignored test `ai_battle_simulation`
(`ORPHEUS_AI_BATTLE_PLAN`, `ORPHEUS_AI_BATTLE_DIR`), then
`py -3 grade.py <output dir>` from inside the directory holding the reports.
