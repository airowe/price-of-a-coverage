import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from conftest import AWAY, GAME, HOME, live_frame, write_game
from coverage_price import cli, report
from coverage_price.constants import OFFSETS
from coverage_price.containment import CONTAINMENT_COLUMNS
from coverage_price.eventstudy import SPACE_COLUMNS
from coverage_price.pricing import PRICE_COLUMNS

PICK_FRAME = 1000
REAL_DATA = Path(__file__).parents[1] / "data" / "opendata-basketball"
REAL_GAME = 114243
TABLE_KEYS = {
    "curves", "pick_coverage", "gaps", "controls", "depth_by_label",
    "depth_dose_response", "prices", "sensitivity", "pick_coverage_direct",
    "containment", "containment_gaps", "containment_curves", "containment_by_depth",
}  # fmt: skip


def _synthetic_game(tmp_path):
    pick = {
        "id": "pick-1", "frame": PICK_FRAME, "chanceId": "chance-1", "ballhandlerId": 1,
        "screenerId": 2, "ballhandlerDefId": 11, "screenerDefId": 12, "offTeamId": HOME,
        "defTeamId": AWAY, "bhrDefType": "over", "scrDefType": "soft",
        # The screener (player 2) is tracked at (-30, -10); tracking y is the event y negated.
        "location": [-30.0, 10.0],
    }  # fmt: skip
    frames = [live_frame(PICK_FRAME + o) for o in OFFSETS]
    return write_game(tmp_path, GAME, events={"picks": [pick]}, frames=frames)


def _space(n_games=4, per_cell=40, seed=0):
    """Synthetic pick results: `show` creates 1 ft more than `drop` for every role."""
    rng = np.random.default_rng(seed)
    rows = []
    for game in range(n_games):
        for cov, shift in (("show", 1.0), ("drop", 0.0)):
            for i in range(per_cell):
                for role in ("main", "second", "other_max", "team_mean"):
                    for offset in OFFSETS:
                        rows.append((
                            f"pick-{game}-{cov}-{i}", game, "pick", "over", cov, i % 2 == 0,
                            role, offset, 6.0, rng.normal(shift, 1.0),
                        ))  # fmt: skip
        for i in range(10):
            for role in ("other_max", "team_mean"):
                for offset in OFFSETS:
                    rows.append((
                        f"control-{game}-{i}", game, "control", "none", "none", False,
                        role, offset, 6.0, rng.normal(0.0, 1.0),
                    ))  # fmt: skip
    return pd.DataFrame(rows, columns=SPACE_COLUMNS)


def _depth(space):
    picks = space[space.kind == "pick"].drop_duplicates("action_id")
    depth = np.where(picks.second_cov == "drop", 5.0, -1.0)
    return pd.DataFrame({"action_id": picks.action_id.to_numpy(), "depth_ft": depth})


SHOW_PROGRESS_FT, DROP_PROGRESS_FT = -5.0, -9.0  # change in handler's distance to the hoop
SHOW_PAINT_SHARE, DROP_PAINT_SHARE = 0.1, 0.4


def _containment(space, seed=0):
    """Synthetic containment: against a drop the handler gets 4 ft closer and reaches the
    paint more often than against a show."""
    rng = np.random.default_rng(seed)
    picks = space[space.kind == "pick"].drop_duplicates("action_id")
    rows = []
    for pick in picks.itertuples(index=False):
        drop = pick.second_cov == "drop"
        paint = rng.random() < (DROP_PAINT_SHARE if drop else SHOW_PAINT_SHARE)
        for offset in OFFSETS:
            progress = (DROP_PROGRESS_FT if drop else SHOW_PROGRESS_FT) * max(offset, 0) / 50
            rows.append((
                pick.action_id, pick.game_id, "pick", pick.main_cov, pick.second_cov, pick.direct,
                offset, 30.0, progress + rng.normal(0, 0.5), paint and offset >= 50,
            ))  # fmt: skip
    return pd.DataFrame(rows, columns=CONTAINMENT_COLUMNS)


def _prices():
    rows = [("screener", "show", 100, 0.3, 0.1, 0.04, 0.02), ("screener", "drop", 100, 0.2, 0.08, 0.02, 0.01),
            ("handler", "over", 100, 0.7, 0.15, 0.15, 0.1), ("handler", "under", 100, 0.77, 0.17, 0.14, 0.09)]  # fmt: skip
    return pd.DataFrame(rows, columns=PRICE_COLUMNS)


def _tables():
    space = _space()
    sensitivity = report.sensitivity_table({(3.0, -15): space}, n_boot=200)
    return report.build_tables(
        space, _depth(space), _prices(), sensitivity, n_boot=200, n_perm=200,
        containment=_containment(space),
    )  # fmt: skip


def test_run_game_on_a_synthetic_game_returns_expected_shapes(tmp_path):
    space, depth, counts = report.run_game(_synthetic_game(tmp_path), aliases={})
    assert list(space.columns) == SPACE_COLUMNS
    assert set(space.kind) == {"pick"} and set(space.second_cov) == {"drop"}
    assert space.delta_ft.abs().max() == pytest.approx(0.0)
    assert list(depth.columns) == ["action_id", "depth_ft"] and len(depth) == 1
    assert counts["actions"] == {"pick": 1}


def test_build_tables_has_every_documented_key():
    tables = _tables()
    assert set(tables) == TABLE_KEYS
    assert all(isinstance(t, pd.DataFrame) and not t.empty for t in tables.values())


def test_gaps_table_recovers_the_planted_show_minus_drop_gap():
    gaps = _tables()["gaps"]
    row = gaps[(gaps.contrast == "show - drop") & (gaps.role == "team_mean") & (gaps.offset == 25)]
    assert row.gap_ft.iloc[0] == pytest.approx(1.0, abs=0.3)
    assert row.games_same_sign.iloc[0] == row.n_games.iloc[0] == 4


def test_depth_by_label_puts_drop_deeper_than_show():
    by_label = _tables()["depth_by_label"].set_index("second_cov")
    assert by_label.loc["drop", "median_depth_ft"] > by_label.loc["show", "median_depth_ft"]


def test_depth_dose_response_bins_are_ordered_and_counted():
    dose = _tables()["depth_dose_response"]
    team = dose[dose.role == "team_mean"]
    assert list(team.depth_bin) == [b for b in report.DEPTH_BIN_LABELS if b in set(team.depth_bin)]
    assert team.n.sum() == 4 * 2 * 40


def test_sensitivity_has_one_row_per_setting_and_offset():
    table = report.sensitivity_table({(3.0, -15): _space(), (5.0, -15): _space(seed=1)}, n_boot=100)
    assert len(table) == 2 * len(report.SENSITIVITY_OFFSETS)
    assert set(table.max_pred_error) == {3.0, 5.0}
    assert (table.gap_ft > 0).all()


def test_figures_are_written(tmp_path):
    tables = _tables()
    one, two = tmp_path / "fig1.png", tmp_path / "fig2.png"
    report.figure_curves(tables, one)
    report.figure_space_vs_points(tables, two)
    assert one.stat().st_size > 1000 and two.stat().st_size > 1000


def test_reproduce_fails_clearly_when_data_dir_is_missing(tmp_path, capsys):
    code = cli.main(
        ["reproduce", "--data-dir", str(tmp_path / "nope"), "--out", str(tmp_path / "out")]
    )
    assert code == 2
    assert "download_data.sh" in capsys.readouterr().err


def test_reproduce_writes_tables_figures_and_summary(tmp_path):
    _synthetic_game(tmp_path)
    (tmp_path / "data" / "aggregates").mkdir()
    agg = {"player_id": [1], "team_name": ["A"]}
    for role, covs in (("handler", ("over", "under", "switch", "ice", "blitz")),
                       ("screener", ("soft", "show", "switch", "ice", "blitz"))):  # fmt: skip
        for cov in covs:
            for metric in ("picks", "points", "score", "assist", "turnover"):
                agg[f"{role}_{metric}_vs_{cov}"] = [10]
    pd.DataFrame(agg).to_csv(
        tmp_path / "data" / "aggregates" / "acb_picksaggregates_20252026.csv", index=False
    )
    out = tmp_path / "results"
    assert cli.main(["reproduce", "--data-dir", str(tmp_path), "--out", str(out), "--quick"]) == 0
    assert {p.stem for p in (out / "tables").glob("*.csv")} == TABLE_KEYS
    assert (out / "fig1_curves.png").exists() and (out / "fig2_space_vs_points.png").exists()
    summary = json.loads((out / "summary.json").read_text())
    assert summary["games"] == 1 and summary["actions"] == {"pick": 1}


@pytest.mark.skipif(not REAL_DATA.exists(), reason="open data not downloaded")
def test_real_game_openness_matches_supplied_shot_distance():
    from coverage_price.loader import load_aliases, load_events, load_game, read_frames
    from coverage_price.openness import openness

    game_dir = REAL_DATA / "data" / "matches" / str(REAL_GAME)
    aliases = load_aliases(REAL_DATA)
    game, shots = load_game(game_dir), load_events(game_dir, aliases)["shots"]
    shots = shots.dropna(subset=["closestDefDist"])
    frames = read_frames(game_dir, game, set(shots.startFrame), aliases)
    sides = shots.rename(
        columns={"startFrame": "frame", "offTeamId": "off_team_id", "defTeamId": "def_team_id"}
    )[["frame", "off_team_id", "def_team_id"]]
    ours = openness(frames, sides).rename(columns={"frame": "startFrame", "player_id": "shooterId"})
    both = shots.merge(ours, on=["startFrame", "shooterId"])
    assert len(both) > 100
    error = (both.dist_ft - both.closestDefDist).abs()
    assert error.median() < 0.1
    assert (error < 1.0).mean() > 0.95


def test_priced_points_leave_out_coverages_too_thin_for_a_range():
    tables = _tables()
    thin = tables["pick_coverage"].iloc[[0]].assign(coverage="blitz", n=4, lo=np.nan, hi=np.nan)
    thin = thin.assign(cov_role="second_cov", role="second", offset=report.HEADLINE_OFFSETS[0])
    tables["pick_coverage"] = pd.concat([tables["pick_coverage"], thin], ignore_index=True)
    blitz_price = pd.DataFrame(
        [("screener", "blitz", 67, 0.43, 0.09, 0.09, 0.0)], columns=PRICE_COLUMNS
    )
    tables["prices"] = pd.concat([tables["prices"], blitz_price], ignore_index=True)
    tables["pick_coverage_direct"] = tables["pick_coverage"]
    points = report.priced_points(
        tables, price_role="screener", role="second", cov_role="second_cov"
    )
    assert set(points.coverage) == {"show", "drop"}
    assert {"mean_delta_ft", "lo", "hi", "points_per_pick"} <= set(points.columns)


def test_direct_table_counts_only_picks_that_led_directly_to_an_outcome():
    tables = _tables()
    index = ["cov_role", "role", "offset", "coverage"]
    every = tables["pick_coverage"].set_index(index).n
    direct = tables["pick_coverage_direct"].set_index(index).n
    cell = ("second_cov", "second", report.HEADLINE_OFFSETS[0], "show")
    assert direct[cell] == every[cell] / 2  # the fixture marks every other pick direct


def test_omnibus_p_is_blank_for_coverages_too_thin_to_be_in_the_test():
    space = _space()
    thin = space[space.action_id == space.action_id.iloc[0]].assign(
        second_cov="blitz", action_id="thin"
    )
    sensitivity = report.sensitivity_table({(3.0, -15): space}, n_boot=50)
    tables = report.build_tables(
        pd.concat([space, thin]), _depth(space), _prices(), sensitivity, n_boot=50, n_perm=50
    )
    by_cov = tables["pick_coverage"][tables["pick_coverage"].cov_role == "second_cov"]
    assert "permutation_p" not in by_cov.columns
    assert by_cov[by_cov.coverage == "blitz"].omnibus_p.isna().all()
    assert by_cov[by_cov.coverage == "show"].omnibus_p.notna().all()


def test_reproduce_fails_clearly_when_there_are_no_games(tmp_path, capsys):
    (tmp_path / "data" / "matches").mkdir(parents=True)
    assert cli.main(["reproduce", "--data-dir", str(tmp_path), "--out", str(tmp_path / "o")]) == 2
    assert "download_data.sh" in capsys.readouterr().err


def _containment_gap(measure, offset):
    gaps = _tables()["containment_gaps"]
    row = gaps[
        (gaps.contrast == "show - drop") & (gaps.measure == measure) & (gaps.offset == offset)
    ]
    return row.iloc[0]


def test_containment_gap_recovers_the_planted_difference_in_progress():
    row = _containment_gap("hoop_distance_ft", 50)
    assert row.gap == pytest.approx(SHOW_PROGRESS_FT - DROP_PROGRESS_FT, abs=0.3)
    assert row.lo > 0 and row.games_same_sign == row.n_games == 4


def test_containment_gap_recovers_the_planted_difference_in_paint_touches():
    row = _containment_gap("paint_share", 75)
    assert row.gap == pytest.approx(SHOW_PAINT_SHARE - DROP_PAINT_SHARE, abs=0.1)
    assert row.hi < 0


def test_containment_table_reports_progress_and_paint_share_by_coverage():
    table = _tables()["containment"]
    drop = table[
        (table.cov_role == "second_cov") & (table.coverage == "drop") & (table.offset == 50)
    ]
    assert drop.n.iloc[0] == 4 * 40
    assert drop.mean_delta_ft.iloc[0] == pytest.approx(DROP_PROGRESS_FT, abs=0.2)
    assert drop.paint_share.iloc[0] == pytest.approx(DROP_PAINT_SHARE, abs=0.1)
    assert drop.paint_lo.iloc[0] <= drop.paint_share.iloc[0] <= drop.paint_hi.iloc[0]


def test_containment_by_depth_shows_more_progress_against_a_deeper_defender():
    by_depth = _tables()["containment_by_depth"].set_index("depth_bin")
    # The fixture puts drops 5 ft below the screen and shows 1 ft above it.
    assert (
        by_depth.loc["3-6 ft", "mean_delta_ft"]
        < by_depth.loc["above screen (<0 ft)", "mean_delta_ft"]
    )
    # One row per pick: a merge that duplicated or dropped rows would change the counts.
    assert by_depth.n.sum() == 4 * 2 * 40


def test_containment_curves_cover_every_offset_for_the_figure():
    curves = _tables()["containment_curves"]
    assert set(curves[curves.coverage == "show"].offset) == set(OFFSETS)
    assert {"seconds", "mean_delta_ft", "lo", "hi", "n"} <= set(curves.columns)


def test_tables_without_containment_keep_the_original_set():
    space = _space()
    sensitivity = report.sensitivity_table({(3.0, -15): space}, n_boot=50)
    tables = report.build_tables(space, _depth(space), _prices(), sensitivity, n_boot=50, n_perm=50)
    assert not any(name.startswith("containment") for name in tables)


def test_figure_one_gains_a_containment_panel(tmp_path):
    with_panel, without = tmp_path / "with.png", tmp_path / "without.png"
    tables = _tables()
    report.figure_curves(tables, with_panel)
    report.figure_curves(
        {k: v for k, v in tables.items() if not k.startswith("containment")}, without
    )
    from PIL import Image

    assert Image.open(with_panel).size[0] > Image.open(without).size[0]
