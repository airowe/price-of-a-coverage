import numpy as np
import pandas as pd
import pytest

from conftest import AWAY, DEFAULT_AWAY_XY, DEFAULT_HOME_XY, GAME, HOME, live_frame, to_table
from coverage_price.actions import ACTION_COLUMNS
from coverage_price.constants import HOOP_XY, MAX_PRED_ERROR_FT, OFFSETS
from coverage_price.containment import CONTAINMENT_BASELINE, CONTAINMENT_COLUMNS, handler_progress

FRAME = 1000
HANDLER, SCREENER = 1, 2
SCREENER_XY = (-20.0, 4.0)  # event frame; a pick's `location` is the screener's position
START_XY = (-8.0, 6.0)  # handler before the screen, well outside the arc
DRIVE_FT_PER_STEP = 1.5  # toward the hoop along x, each sampled offset after the screen
PAINT_SPOT = (-35.0, 2.0)  # inside the key
AFTER = 25
TOO_NOISY = MAX_PRED_ERROR_FT + 1.0


def _pick(**overrides):
    row = {
        "action_id": "pick-1", "kind": "pick", "game_id": GAME, "frame": FRAME,
        "main_id": HANDLER, "second_id": SCREENER, "second_def_id": 12,
        "off_team_id": HOME, "def_team_id": AWAY, "main_cov": "over", "second_cov": "show",
        "chance_id": "c1", "end_frame": np.nan, "direct": True,
        "loc_x": SCREENER_XY[0], "loc_y": SCREENER_XY[1],
    }  # fmt: skip
    return pd.DataFrame([{**row, **overrides}], columns=ACTION_COLUMNS)


def _frames(handler_at, x_flip=1, pred_error=None, screener=True, y_flip=-1):
    """Tracking for every offset. `handler_at(offset)` gives the handler's event-frame
    position. As in SkillCorner's files, tracking y is negated, and x too when x_flip is -1."""
    frames = []
    for offset in OFFSETS:
        home = (handler_at(offset), SCREENER_XY, *DEFAULT_HOME_XY[2:])
        home = tuple((x_flip * x, y_flip * y) for x, y in home)
        away = tuple((x_flip * x, y_flip * y) for x, y in DEFAULT_AWAY_XY)
        errors = (pred_error or {}).get(offset, 1.0)
        frame = live_frame(FRAME + offset, home_xy=home, away_xy=away, pred_error=errors)
        if not screener:
            frame["homePlayers"] = [p for p in frame["homePlayers"] if p["playerId"] != SCREENER]
        frames.append(frame)
    return to_table(frames)


def _drive(offset):
    steps = max(offset, 0) // 5
    return (START_XY[0] - DRIVE_FT_PER_STEP * steps, START_XY[1])


def _static(offset):
    return START_XY


def _to_hoop(xy):
    return float(np.hypot(xy[0] - HOOP_XY[0], xy[1] - HOOP_XY[1]))


@pytest.mark.parametrize("x_flip", [1, -1])
def test_a_drive_shows_as_distance_to_the_hoop_lost(x_flip):
    table, skipped = handler_progress(_pick(), _frames(_drive, x_flip=x_flip))
    assert list(table.columns) == CONTAINMENT_COLUMNS
    row = table[table.offset == AFTER].iloc[0]
    assert row.baseline_ft == pytest.approx(_to_hoop(START_XY))
    assert row.delta_ft == pytest.approx(_to_hoop(_drive(AFTER)) - _to_hoop(START_XY))
    assert row.delta_ft < 0
    assert (row.kind, row.second_cov, row.main_cov, row.game_id) == ("pick", "show", "over", GAME)
    assert sum(skipped.values()) == 0


def test_a_handler_who_stays_put_has_no_progress_and_no_paint_touch():
    table, _ = handler_progress(_pick(), _frames(_static))
    assert len(table) == len(OFFSETS)
    assert table.delta_ft.abs().max() == pytest.approx(0.0)
    assert not table.reached_paint.any()


def test_paint_touch_is_recorded_from_the_moment_it_happens():
    touch_at = 30
    table, _ = handler_progress(
        _pick(), _frames(lambda o: PAINT_SPOT if o == touch_at else START_XY)
    )
    reached = table.set_index("offset").reached_paint
    assert not reached[touch_at - 5]
    assert reached[touch_at] and reached[max(OFFSETS)]


def test_being_in_the_paint_before_the_screen_does_not_count():
    table, _ = handler_progress(_pick(), _frames(lambda o: PAINT_SPOT if o < 0 else START_XY))
    assert not table.reached_paint.any()


def test_offsets_after_the_chance_ends_are_dropped():
    ends_after = 30
    table, _ = handler_progress(_pick(end_frame=FRAME + ends_after), _frames(_drive))
    assert table.offset.max() == ends_after


def test_a_noisy_handler_position_drops_that_offset_only():
    table, _ = handler_progress(_pick(), _frames(_drive, pred_error={AFTER: {HANDLER: TOO_NOISY}}))
    assert AFTER not in set(table.offset) and len(table) == len(OFFSETS) - 1


def test_a_noisy_baseline_drops_the_pick_and_counts_it():
    frames = _frames(_drive, pred_error={CONTAINMENT_BASELINE: {HANDLER: TOO_NOISY}})
    table, skipped = handler_progress(_pick(), frames)
    assert table.empty and skipped["no_baseline"] == 1


def test_null_location_is_skipped_and_counted():
    table, skipped = handler_progress(_pick(loc_x=np.nan), _frames(_drive))
    assert table.empty and skipped["null_location"] == 1


def test_untracked_screener_is_skipped_and_counted():
    table, skipped = handler_progress(_pick(), _frames(_drive, screener=False))
    assert table.empty and skipped["screener_not_tracked"] == 1


def test_only_picks_are_measured():
    drive_action = _pick(kind="drive", second_id=np.nan)
    table, skipped = handler_progress(drive_action, _frames(_drive))
    assert table.empty and sum(skipped.values()) == 0


APPROACH_FT = 6.0  # the handler is already this much closer by the time the screen is set


def test_progress_is_measured_from_the_screen_not_from_before_it():
    # Moving toward the hoop before the screen is not something the coverage allowed.
    def approach_then_stop(offset):
        return (START_XY[0] - (APPROACH_FT if offset >= 0 else 0.0), START_XY[1])

    table, _ = handler_progress(_pick(), _frames(approach_then_stop))
    assert CONTAINMENT_BASELINE == 0
    after = table[table.offset == AFTER].iloc[0]
    before = table[table.offset == min(OFFSETS)].iloc[0]
    assert after.delta_ft == pytest.approx(0.0)
    assert before.delta_ft > 0  # further from the hoop before the screen than at it


@pytest.mark.parametrize(
    ("spot", "inside"),
    [
        ((-35.0, 2.0), True),
        ((-26.0, 2.0), False),  # a foot above the free-throw line
        ((-35.0, 9.0), False),  # a foot outside the lane line
        ((-47.0, 2.0), False),  # behind the baseline
    ],
)
@pytest.mark.parametrize("x_flip", [1, -1])
def test_paint_is_the_key_and_nothing_else(spot, inside, x_flip):
    table, _ = handler_progress(
        _pick(), _frames(lambda o: spot if o > 0 else START_XY, x_flip=x_flip)
    )
    assert bool(table.reached_paint.iloc[-1]) is inside


def test_a_screen_whose_location_was_rotated_from_the_backcourt_is_skipped():
    # For a screen set behind half court the provider rotates the location onto the
    # offensive side, so tracking y matches the event y instead of its negative and the
    # side of the court cannot be trusted.
    table, skipped = handler_progress(_pick(), _frames(_drive, y_flip=1))
    assert table.empty and skipped["behind_half_court"] == 1
