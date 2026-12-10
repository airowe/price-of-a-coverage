# The Price of a Coverage

**How much space does each way of guarding a ball screen give up, and what does it buy?**

An entry for the PySport Analytics Cup 2.0 (basketball), built only on SkillCorner's
open ACB 2025-26 data.

## Why this question

Every game plan includes a decision about ball screens: drop the big, show, or switch.
Coaches judge those choices by what they give up, and public numbers usually stop at
points per possession. Points are the last link in the chain. The first link is space:
who gets open, by how much, and how quickly the defense gets it back.

My first idea, that a defender's closing speed would predict makes better than his
distance, failed: on 1,278 shots even the supplied distance barely predicted makes. Makes
are noisy and rare; space is measured for every player in every frame.

## What I did

1. **Openness.** For every offensive player in every frame, the distance to the nearest
   defender. A measurement only counts when SkillCorner's own error estimate for both
   players is 3 ft or less. Anything else is left out, never treated as zero.
2. **Space created.** For each of 1,520 ball screens (and 2,465 handoffs, off-ball
   screens, drives, isolations and post-ups), the change in openness from 0.6 seconds
   before the action to each moment up to 3 seconds after, for the ball handler, the
   screener, the most open other teammate, and the team average. A window stops when
   the scoring chance ends.
3. **Honest ranges.** Actions in the same game are not independent, so every range
   comes from resampling whole games, and coverage labels are shuffled only within a
   game. Random moments with no action serve as a control.
4. **Containment.** How much closer the ball handler gets to the hoop from the moment
   of the screen, and whether he reaches the paint.
5. **A check that does not use the labels.** SkillCorner derives its coverage labels
   from the same tracking, so I also measured how far below the screen the screener's
   defender stands, in feet, and asked whether both results follow that number.
6. **Price.** Season points per pick by coverage, from SkillCorner's aggregates
   (about 22,000 picks that led directly to a shot, assist or foul).

## What I found

![What a ball-screen coverage gives up, and what it buys](results/fig1_curves.png)

One second after the screen, a **show** has opened 0.99 ft of space per offensive player
(range 0.88 to 1.12); a **drop** has opened 0.31 ft (0.14 to 0.43). The difference,
0.68 ft per player, has the same sign in all 10 games and survives every setting I
varied. The screener gains 1.5 ft against a show and 0.3 ft against a drop, and the most
open teammate gains 2.0 ft against 0.6 ft.

The other side of the trade is containment. Within three seconds of the screen the
handler has reached the paint on 27% of drops and 14% of shows (13 points apart, 8 to 18).
Two seconds after it he is 9.9 ft closer to the hoop against a drop and 6.2 ft against a
show: 3.7 ft apart (2.6 to 4.8). Both hold in all 10 games.

The label-free check agrees. Drops sit a median 5.5 ft below the screen and shows
2.4 ft. With that defender within 3 ft of the screen, about 1 ft of space opens and the
handler gains 6 ft; beyond 6 ft, no space opens and he gains 11 ft.

![Space created against season points per pick](results/fig2_space_vs_points.png)

The roles that gain space are the ones that score. Over the season, screeners produce
0.31 points per pick against a show and 0.22 against a drop; handlers produce 0.77 when
their defender goes under the screen and 0.70 when he goes over.

## The other calls

A ball screen also means choosing who runs it. For each of 1,299 direct picks, I priced
every handler–screener pair the five on the floor could have used. Each price is the
pair's season points per direct pick, pulled toward the league average; a player needs 30
season picks in a role to count. On average the best pair was worth 0.115 more points per
pick (0.104 to 0.125). But in 80% of picks the two cannot be told apart: the gap sits
inside its own 95% range. Season rates ignore the moment, so this shows how rarely a
season of picks separates one pair from another, not which pair a coach should have chosen.

## What this does not show

- Coverages are chosen, not assigned. Teams show against some handlers and drop against
  others, so these numbers describe what happened, not what switching coverage would do.
- Space is not points. The scoring link is by coverage across a season, not pick by pick.
- The screener's own gain against a show is close to how a show is defined, and
  handlers facing a drop were already closing on the hoop faster before the screen. The teammate, team-average and
  depth results carry the argument.
- Ten games, one league, one season. Blitz and ice appear too rarely to say anything.

## Open-source potential

The package is small and reusable: a loader for SkillCorner's basketball format (which
`kloppy` does not document support for), an openness measure with an explicit quality
gate, and an event-study engine that works for any action or coverage, with
game-resampled ranges built in. A natural next step is contributing the loader to
`kloppy` and running the same study on more games.

## Reproduce

Requires [uv](https://docs.astral.sh/uv/), `git` and [git-lfs](https://git-lfs.com).
The data (about 400 MB) is downloaded at a pinned version and is not part of this
repository.

```bash
uv sync
bash scripts/download_data.sh
uv run coverage-price reproduce
```

This writes every table and both figures to `results/` in under a minute. To redraw a typical ball screen
as moving dots:

```bash
uv run coverage-price replay --coverage show --out results/replay_show.gif
```


Data: [SkillCorner Open Data, Basketball](https://github.com/SkillCorner/opendata-basketball).
Licence: MIT, see `LICENSE.md`.
