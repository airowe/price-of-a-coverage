# Results audit and writing outline

For Adam. Numbers below come from `uv run coverage-price reproduce` on 10 November 2026
(10 games, about 16 seconds, tables identical in a fresh copy of the project), after
the fixes from the independent code review (section 7).
The README and video must be in your own words; this file gives you the numbers and
a structure, not prose to paste.

All distances are feet of nearest-defender distance. Ranges are 95%, from resampling
whole games. "+1 s" means one second after the screen, measured against 0.6 s before it.
A window stops when the possession's scoring chance ends.

## 1. Audit: package against the provisional numbers in the spec

| Quantity | Spec (throwaway scripts) | Package | Moved? |
|---|---|---|---|
| Team-average space at +1 s, show | +0.93 | +0.99 [0.88, 1.12], n=526 | No |
| Team-average space at +1 s, drop | +0.18 | +0.31 [0.14, 0.43], n=549 | No (+0.13) |
| Show minus drop, team average, +1 s | 0.54 to 0.98 | 0.68 [0.52, 0.85] | No |
| Games with the same sign | 10 of 10 | 10 of 10 | No |
| Handler, under minus over, +1 s | about +1.36 | +1.32 [0.98, 1.65], 10 of 10 games | No |
| No-action control, team average, +1 s | −0.17 | −0.22 [−0.45, +0.01], n=98 | No |
| Season points per pick, screener vs show | 0.306 | 0.306 (9,498 picks) | No |
| Season points per pick, screener vs drop | 0.216 | 0.217 (8,218 picks) | No |
| Season points per pick, handler vs under | 0.770 | 0.770 (3,302 picks) | No |
| Season points per pick, handler vs over | 0.699 | 0.699 (14,501 picks) | No |

Nothing moved by more than 0.2 ft or 0.02 points. The small shifts come from the
eligibility gate (tracking error of 3 ft or less) and from stopping each window at the
end of the chance, neither of which the throwaway scripts had.

## 2. The three decisive checks

**Is drop deeper than show in the tracking? Yes.**

| SkillCorner label | Picks | Median depth below the screen |
|---|---|---|
| drop (`soft`) | 652 | 5.4 ft |
| switch | 213 | 3.2 ft |
| show | 607 | 2.4 ft |

So `soft` is drop. Note that "show" here is a defender about 2 ft below the screen
on average, not a hard hedge above it: 93% of shows are still below the screen
(99% of drops are).

**Does space created fall as the defender plays deeper? Yes.**

| Screener's defender depth | Picks | Team-average space at +1 s |
|---|---|---|
| Above the screen (< 0 ft) | 56 | +0.92 [0.60, 1.24] |
| 0–3 ft | 447 | +1.02 [0.90, 1.16] |
| 3–6 ft | 492 | +0.49 [0.35, 0.64] |
| Deep (> 6 ft) | 289 | +0.05 [−0.16, 0.20] |

About 1 ft when the defender is at or above the screen or within 3 ft below it, half
that at 3–6 ft, and nothing beyond 6 ft, without using any label. The first two groups
are not distinguishable from each other.

**Does the show-minus-drop gap keep its sign under other settings? Yes.**
Varying one setting at a time, error gate (2, 3, 5 ft) or baseline (0.4, 0.6, 1.0 s
before), at three horizons (+1.0, +1.6, +2.0 s) gives 15 cases. The gap is between 0.63
and 1.06 ft in all of them, each with a range above zero and the same sign in 10 of 10
games. The full 27-cell cross was not run.

None of the three stop conditions in the plan was met.

## 3. Headline numbers you can quote

Ball screens, by the screener's defender, at +1 s:

| Coverage | Picks | Screener | Most open teammate | Team average |
|---|---|---|---|---|
| Show | ~600 | +1.54 [1.28, 1.79] | +1.97 [1.71, 2.17] | +0.99 [0.88, 1.12] |
| Drop | ~635 | +0.31 [0.06, 0.63] | +0.56 [0.21, 0.82] | +0.31 [0.14, 0.43] |
| Switch | ~212 | −0.41 [−0.73, −0.13] | +1.09 [0.62, 1.63] | +0.30 [0.16, 0.47] |

- Handler at +2 s: −0.22 against a show, −1.23 against a drop, −1.30 against a switch.
  Showing leaves the handler freer two seconds on as well.
- Handler by own defender at +1 s: −0.04 when the defender goes under, −1.35 over.
  By +2 s that difference is gone (−0.12 [−0.60, 0.40]).

Other actions at +1.6 s (supporting, same engine):

| Action | n | Main player | Most open teammate | Team average |
|---|---|---|---|---|
| Drive | ~600 | −3.51 | +1.48 | +0.40 |
| Handoff | ~400 | −1.46 | +1.94 | +0.62 |
| Off-ball screen | ~1,000 | +0.59 | +1.09 | +0.73 |
| Isolation | ~172 | −1.89 | +0.64 | +0.22 |
| No-action control | 91 | — | −0.65 | −0.43 |

Off-ball screens, cutter at +1 s: +1.43 when the defender goes around the screen
(`whip`, n=414), +0.56 when trailing (n=550).

Coverage: 96–97% of picks give an eligible handler and screener measurement at +1 s;
85% give an eligible team average (all five players must pass the gate).
Blitz (4 picks) and ice (13–14) are too rare in 10 games to say anything; they are in
the tables with their counts and no range.

## 4. Argument outline (structure only)

- **Question.** What does each way of guarding a ball screen give up, to whom, for how long?
- **Why it matters.** Coverage choice is a weekly coaching decision; public work prices
  coverages by points, not by the space that produces them.
- **Method in three steps.** Nearest-defender distance for every offensive player, every
  frame, gated on tracking error. Change from just before each action to three seconds
  after. Ranges by resampling whole games; a label-free check using defender depth.
- **Figure 1** (`results/fig1_curves.png`): space-created curves for screener, most open
  teammate and team average, by coverage.
- **Figure 2** (`results/fig2_space_vs_points.png`): space created in the tracked games
  against season points per pick, by coverage, for screener and handler.
- **Finding.** Showing opens about 0.7 ft more per offensive player than dropping, and
  the roles that gain space are the ones that score more over the season.
- **What it does not show.** Listed in section 5.
- **Open-source potential.** A loader for SkillCorner's basketball format, an openness
  measure with an honest quality gate, and an event-study engine that works for any
  action. `kloppy`'s documented SkillCorner loader covers football only; I found no
  mention of basketball in its docs or in a web search (not a check of its source code).

## 5. Weaknesses to state

- SkillCorner derives the coverage labels from the same tracking, so the screener's own
  gain against a show is close to definitional. The teammate, team-average and depth
  results carry the claim.
- Space is not points. The scoring link is by coverage over the season, not pick by pick,
  and the season file counts only picks that ended directly in a shot, assist or foul.
- Three coverages per role have enough picks for a range, so Figure 2 is three points a panel.
- Coverages are chosen, not assigned: teams show against some handlers and drop against
  others. These are descriptions of what happened, not the effect of switching coverage.
- Ten games, one league, one season, and only ten games to resample, so the ranges are
  probably a little narrow.
- The no-action control uses the most open of all five players, while actions use the
  most open of the three not involved. Compare team averages, not that column.

## 6. Submission checklist

- [ ] README at most 1,000 words, at most two figures or tables in total, your own words
- [ ] README includes run instructions for a clean environment (the three commands in the stub)
- [ ] `LICENSE.md` present (done, MIT)
- [ ] Data not committed (`data/` is git-ignored)
- [ ] Clean-install run passes (done locally on a copy; repeat from a real clone once pushed)
- [ ] Video at most three minutes, presented and voiced by you, on YouTube
- [ ] Repository public
- [ ] Submitted at submissions.analytics-cup.org by 16 December (deadline 18 December)

## 7. What the independent code review changed

A fresh reviewer read the whole project and re-ran it. Three findings were fixed, each
with a test that failed first:

- **Depth orientation was wrong for 74 of 1,509 picks.** A pick's recorded location is
  the screener's position, and tracking maps onto it by a mirror in x, not the point
  reflection the code assumed. The earlier "defenders above the screen break the pattern"
  result was this bug. No headline show-versus-drop number depended on it.
- **Windows ran past the end of the chance** (about 1% of picks at +1 s, 3–4% at +2 s,
  12% at +3 s). They now stop there.
- **Two tests would have passed with the wrong resampling.** Added tests that fail unless
  ranges come from resampling games and label shuffles stay within a game. These two
  passed against the existing code on first run; I did not watch them fail.

Left as they are, for you to decide:

- The `permutation_p` column in `pick_coverage.csv` is one test across all well-populated
  coverages, repeated on every row. It is not a show-versus-drop p-value. Do not quote it
  as one; quote the gap and its range.
- The eligibility gate uses SkillCorner's error estimate only, not its on-screen flag.
  The spec named both. Tightening the gate to 2 ft does not change the result.
- `scripts/download_data.sh` fetches the latest SkillCorner data, not a pinned version.
  If they update the files, the numbers could shift. Worth pinning before you submit.
- `results/` is git-ignored, so figures in the README need to be copied somewhere tracked.
- `uv.lock` should be committed with the code.

## 8. Added after the first commit

- **Figure 2 now compares like with like.** The season file prices only picks that led
  directly to a shot, assist or foul, so the tracked side of Figure 2 uses those picks
  too (`results/tables/pick_coverage_direct.csv`). The picture is the same: screener
  +1.39 ft against a show (318 picks) and +0.26 against a drop (354); handler −0.13
  when the defender goes under (121) and −1.33 over (545).
- **Replay clips for the video.** `uv run coverage-price replay --coverage show --out
  results/replay_show.gif` draws the pick whose team-average space created is nearest
  the median for that coverage, so the example is typical rather than flattering. Use
  `.mp4` instead of `.gif` for video editing. Clips are not tracked in git.
- **Review minors fixed:** the coverage-table p-value is renamed `omnibus_p` and blank
  for coverages too thin to be in the test; the five-a-side check counts distinct
  players; two teams acting in the same frame are kept apart; an empty data folder
  gives a clear error; four weak tests strengthened.
- **README.** The current `README.md` is a complete draft (839 words, two figures)
  written for you, not by you. The rules ask for your own words, so rewrite it in your
  voice before submitting and keep it aligned with what you say in the video.

## 9. The other calls

Numbers only, from `results/summary.json` (`other_calls`) and `results/menus.csv` after a
full `uv run coverage-price reproduce`. Design: `docs/superpowers/specs/2026-11-13-the-other-calls-design.md`.

- **Fixed before any menu was seen:**
  - A player is offered in a role only with at least 30 direct picks in it (`min_role_picks`).
  - Rates are shrunk toward the league as if each player had 50 extra picks at the league
    rate (`prior_picks`).
  - Coverages are pooled.
  - Pair price = handler rate + screener rate − (handler's assists to the screener × league
    points per screener basket, 2.14).
- **Picks priced:** 1,316 picks in 10 games whose pick frame and baseline frame both pass
  the tracking gate with five a side. 1,299 have at least one pair
  beside the one used; 17 were left out because no other pair passed the 30-pick rule.
  - Menus run to a median of 5 pairs (max 12).
  - In 173 picks the pair actually used was itself below 30 picks in a role.
- **Too close to call:** in 80.4% of the 1,299 picks, the pair used cannot be told apart
  from the best pair on its menu: the gap between their prices sits inside its own 95%
  interval, and a player both pairs share in the same role cancels out. In 270 of those
  1,299 the pair used *is* the best pair, which counts as too close; among the other 1,029
  the share is 75.3% (775 picks).
- **Average gap:** the best pair's price minus the used pair's is 0.115 points per direct
  pick, 95% range 0.104–0.125, resampling the 10 games. Quartiles: 0.023 / 0.095 / 0.181;
  90th percentile 0.265.
- **Worked moment:** `pick-114234-4-121`, chosen under the first rule (fourth quarter, margin
  ≤ 6). That set has 162 picks across 7 games; this is its median-gap pick (gap 0.099).
  Fourth quarter, margin 6. Clip: `uv run coverage-price replay --action-id
  pick-114234-4-121 --out results/worked_moment.mp4`.

  | Pair (handler + screener) | Points per direct pick | 95% | |
  |---|---|---|---|
  | Santiago Yusta + Devin Robinson | 0.897 | 0.713–1.080 | best |
  | Trae Bell-Haynes + Devin Robinson | 0.803 | 0.664–0.942 | too close |
  | Devin Robinson + Erik Stevenson | 0.798 | 0.463–1.132 | **used**, too close, below 30 |
  | Santiago Yusta + Bojan Dubljevic | 0.766 | 0.587–0.944 | |
  | Trae Bell-Haynes + Bojan Dubljevic | 0.673 | 0.540–0.806 | too close |

  The table is for you to read from; it is not a README table.
- **Weaknesses to state:**
  - Season prices average over many situations; the moment's score, clock, matchups and
    coverage are not priced.
  - Only who runs the ball screen is on the menu, not other kinds of action.
  - Prices are per direct pick, about half of all picks.
  - The handler-to-screener overlap is estimated, not counted.
  - Screener points include the screener's own assists (598 of them, about a quarter of
    screener points), not only his baskets. Any screener assist to the handler is then in
    both players' totals; the aggregates lump those into `screener_assist_to_other`, so
    this second overlap cannot be removed. It favors pairs whose screener passes.
  - The too-close test treats a player's handler and screener estimates as independent,
    and gives the handler's assist rate no uncertainty of its own.
  - Yusta + Dubljevic's own interval overlaps the best pair's, yet the two can be told
    apart: both have Yusta handling, so only the screeners differ. A reader comparing the
    intervals by eye will expect "too close", so the text has to say why it isn't.
  - Ten tracked games, one league, one season.
- **Reading the result:** the season numbers usually cannot separate the pair used from the
  best pair on the same floor. How you frame that is your call.

## 10. Containment: what a coverage buys (added 10 December)

The entry used to tell one side of the trade. This is the other side, measured with the
same windows, error gate and game-resampled ranges, on 1,501 picks. 19 were left out:
11 with an unusable position at the screen and 8 set behind half court (see below).

Handler's change in distance to the hoop, counted from the frame of the screen
(negative = closer), and the share who have been in the paint:

| Screener's defender | Picks | +1 s | +2 s | +3 s | In the paint within 3 s |
|---|---|---|---|---|---|
| Drop | ~620 | −5.8 | −9.9 [−10.7, −8.9] | −10.3 | 26.8% [22.5, 31.1] |
| Show | ~580 | −3.5 | −6.2 [−7.1, −5.3] | −6.7 | 13.8% [10.8, 16.9] |
| Switch | ~209 | −3.7 | −5.5 [−6.8, −4.5] | −5.2 | 8.7% [5.5, 12.9] |

- Paint within 3 s, show minus drop: −13 points [−18, −8], same sign in 10 of 10 games.
  This is the most robust number: it does not move when picks are compared within bins
  of where the screen was set.
- Distance at +2 s, show minus drop: 3.7 ft [2.6, 4.8], 10 of 10 games.
- By the handler's own defender, within 3 s: 8.2% in the paint going under against 24.2%
  going over (−16 points [−21, −10], 9 of 10 games). Distance at +2 s: 2.0 ft [0.6, 3.3],
  8 of 10 games.
- Without labels, by how deep the screener's defender stands at the screen, handler's
  progress to +2 s: −2.7 ft above the screen (54 picks), −5.6 ft at 0–3 ft, −8.2 ft at
  3–6 ft, −10.8 ft beyond 6 ft.

Tables: `containment.csv`, `containment_gaps.csv`, `containment_curves.csv`,
`containment_by_depth.csv`. Figure 1 has a fourth panel for it.

What the independent review changed, and what to know before quoting it:

- **Progress is counted from the screen, not from 0.6 s before it.** Handlers facing a drop
  were already closing on the hoop faster before the screen: in the 0.6 s before it they
  covered 2.7 ft against a drop and 1.6 ft against a show. Counting from before the screen
  gave a 4.6 ft gap, about 1 ft of which the coverage cannot have caused. That pre-screen
  difference is still a warning: coverage and the handler's intent are not independent.
- **Eight picks set behind half court are left out**, here and in the depth tables. The
  provider records their location rotated onto the offensive side, so the code was
  measuring them against the wrong hoop. Leaving them out moved the "above the screen"
  depth group from +1.1 ft to −2.7 ft; nothing else moved by more than 0.2 ft. It also
  nudged two older numbers: the median drop depth is 5.5 ft (was 5.4), and the
  above-the-screen group in the space table is +1.09 ft (was +0.92).
- **Picks that end early leave the sample.** About 13% of both shows and drops are gone
  by +3 s, mostly because the chance ended. Those picks had penetrated more, so 27% and
  14% slightly understate both; the gap between them is unchanged when only picks seen
  at every offset are used.
- The reviewer also compared within bins of screen location and of the handler's starting
  distance. The distance gap ranged from 2.4 to 5.5 ft across bins and was 2.5 to 2.8 ft
  in a regression that also controlled for pre-screen movement. Treat 3.7 ft as the plain
  description and "about 3 ft" as the conservative reading. Those controls were run by
  the reviewer in throwaway scripts and are not in the package.
- "In the paint" means the handler's tracked position is inside the key at a sampled
  moment (every 0.2 s) after the screen. It is not a touch of the ball.
- A sentence in the earlier README, that showing "does not keep the handler contained",
  was wrong and is gone. It read the handler's nearest-defender distance as containment;
  he was tight against a drop because he had driven into the dropping defender.
