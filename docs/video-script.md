# Video script: The Price of a Coverage

Limit: three minutes, presented and voiced by you. The spoken lines total 425 words: about 2.8 minutes
at a measured 150 words a minute. Time yourself once before recording; if you run past
2:55, cut the "What it doesn't show" section to its first sentence.

Every number here matches the README and `results/tables/`. If you change a number in
one place, change it in the other: the rules ask for the README and video to agree.

Clips to record or export first:

- `results/replay_show.gif` and `results/replay_drop.gif` (re-export as `.mp4` with
  `uv run coverage-price replay --coverage show --out results/replay_show.mp4`)
- `results/fig1_curves.png` and `results/fig2_space_vs_points.png`
- A screen recording of `uv run coverage-price reproduce` finishing (about 16 seconds)
- The worked moment: `uv run coverage-price replay --action-id pick-114234-4-121 --out
  results/worked_moment.mp4`

---

## 0:00 – 0:20 · The question

**On screen:** you on camera, then the show replay clip.

> Every basketball team has to decide how to guard a ball screen. Drop the big man
> back, have him show at the ball, or switch. I'm Adam Rowe, and my project asks a
> simple question about that choice: how much space does each coverage give up, and
> what does it buy?

## 0:20 – 0:45 · Why this problem

**On screen:** you on camera.

> I didn't start here. My first idea was that how fast a defender closes out would
> predict makes better than how close he is. Ten games couldn't show it: makes are too
> rare and too noisy. Space isn't. So I stopped asking whether
> the shot went in, and asked what created the room to take it.

## 0:45 – 1:20 · How it works

**On screen:** the drop replay clip, then a slow scroll of Figure 1's axes.

> For every offensive player, in every frame, I measure the distance to the nearest
> defender, and keep it only when SkillCorner's own error estimate says the tracking
> is good.
>
> Then, for each of fifteen hundred ball screens, I compare that distance just before
> the screen with the three seconds after it. That change is the space created.
>
> Because the coverage labels come from the same tracking, I also measured
> how far below the screen the big man's defender stands, with no labels at all.

## 1:20 – 2:15 · What I found

**On screen:** Figure 1, then Figure 2.

> One second after the screen, a show has opened about one foot of space per offensive
> player. A drop has opened about a third of a foot. That gap shows up in all ten
> games.
>
> The other side is containment. Within three seconds the handler reaches the paint on
> about one in four drops, but one in seven shows. Two seconds after the screen he is
> ten feet closer to the hoop against a drop, and six against a show.
>
> The label-free check agrees. The deeper that defender plays, the less space opens and
> the further the handler gets.
>
> And space lines up with scoring. Across the full season, screeners score about forty
> percent more per pick against a show than against a drop.

## 2:15 – 2:30 · The other calls

**On screen:** the worked-moment replay, then a text card with three pairs and their
prices only, no ranges: Yusta + Robinson 0.90 (best), Robinson + Stevenson 0.80 (used),
Yusta + Dubljevic 0.77.

> The offense has a call too: who runs the screen. I priced every handler and screener
> pair on the floor from season numbers. In four of every five picks, a season of data
> can't tell the pair they ran from the best one.

## 2:30 – 2:42 · What it doesn't show

**On screen:** you on camera.

> A caution. Teams choose their coverage, so this describes what happened, not what
> would happen if a team switched. And season prices ignore the moment. And it's ten
> games from one league.

## 2:42 – 2:55 · Open source

**On screen:** the terminal recording of `reproduce` finishing, then the repository page.

> Everything reproduces with one command in under a minute. The package has three
> reusable parts: a loader for SkillCorner's basketball data, the space measure, and
> an engine that works for any action. Thanks for watching.

---

## Checks behind the spoken numbers

| Line in the script | Source |
|---|---|
| "about one foot" / "about a third of a foot" | Team average at +1 s: show +0.99 ft, drop +0.31 ft |
| "all ten games" | Show minus drop, team average, +1 s: same sign in 10 of 10 |
| "ten feet closer" / "six" | Handler's distance to the hoop, from the screen to +2 s: −9.9 ft against a drop, −6.2 ft against a show (gap 3.7, range 2.6 to 4.8, 10 of 10 games) |
| "one in four drops" / "one in seven shows" | Handler in the paint within 3 s: 26.8% of drops, 13.8% of shows (gap 13 points, range 8 to 18, 10 of 10 games) |
| "the further the handler gets" | Handler's progress from the screen to +2 s by defender depth: −2.7 ft above the screen, −5.6 ft at 0–3 ft, −8.2 ft at 3–6 ft, −10.8 ft beyond 6 ft |
| "about forty percent more" | Season points per pick, screener: 0.306 against a show, 0.217 against a drop (+41%) |
| "fifteen hundred ball screens" | 1,520 picks |
| "under a minute" | About 16 seconds on a laptop, plus the one-time data download |
| "four of every five" | 80.4% of 1,299 picks; 75.3% (775 of 1,029) leaving out picks where the pair used was the best |

Wording notes:

- "The deeper that defender plays, the less space opens" is true from 3 ft down. The two
  shallowest groups (above the screen, and 0–3 ft below it) both sit at about 1 ft and
  can't be told apart. If you have a spare second, "once he's more than three feet below
  the screen" is the precise version.
- Keep the card to prices. Yusta + Dubljevic's range overlaps the best pair's, yet the
  two can be told apart because both have Yusta handling; ranges on screen would mislead.
- The kloppy next step was cut for time and stays in the README only.
