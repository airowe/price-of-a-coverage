"""Containment: how far the ball handler gets toward the hoop after a ball screen.

Space created is what a coverage gives up. This is what it buys: a handler kept away
from the hoop and out of the paint.
"""

from collections.abc import Sequence

import numpy as np
import pandas as pd

from coverage_price.constants import (
    BASELINE_X,
    HOOP_XY,
    KEY_HALF_WIDTH,
    KEY_LENGTH,
    MAX_PRED_ERROR_FT,
    OFFSETS,
)
from coverage_price.depth import location_was_rotated, x_sign

CONTAINMENT_COLUMNS = [
    "action_id", "game_id", "kind", "main_cov", "second_cov", "direct",
    "offset", "baseline_ft", "delta_ft", "reached_paint",
]  # fmt: skip
CONTAINMENT_SKIPS = ("null_location", "screener_not_tracked", "behind_half_court", "no_baseline")
# Progress is counted from the frame of the screen. Handlers are already moving toward the
# hoop before it, at different speeds for different coverages, and that movement is not
# something the coverage allowed.
CONTAINMENT_BASELINE = 0
_KEY_FRONT_X = BASELINE_X + KEY_LENGTH


def _in_paint(x: float, y: float) -> bool:
    return BASELINE_X <= x <= _KEY_FRONT_X and abs(y) <= KEY_HALF_WIDTH


def handler_progress(
    actions: pd.DataFrame,
    frames: pd.DataFrame,
    offsets: Sequence[int] = OFFSETS,
    baseline: int = CONTAINMENT_BASELINE,
    max_pred_error: float = MAX_PRED_ERROR_FT,
) -> tuple[pd.DataFrame, dict[str, int]]:
    """Per pick and offset: the change in the handler's distance to the hoop since the
    screen (negative means closer), and whether he has been in the paint since the screen.

    Only picks are measured: their `location` is the screener's position, which fixes which
    hoop is being attacked; screens set behind half court are skipped because theirs does
    not. Positions with tracking error above the gate are left out, a
    window stops at the end of the chance, and a pick with no usable baseline is skipped.
    Also returns how many picks were skipped and why. One game's actions only.
    """
    skipped = dict.fromkeys(CONTAINMENT_SKIPS, 0)
    position = {
        (int(r.frame), int(r.player_id)): (r.x, r.y, r.pred_error)
        for r in frames.itertuples(index=False)
    }
    rows = []
    for pick in actions[actions.kind == "pick"].itertuples(index=False):
        if pd.isna(pick.loc_x):
            skipped["null_location"] += 1
            continue
        screener = (
            None
            if pd.isna(pick.second_id)
            else position.get((int(pick.frame), int(pick.second_id)))
        )
        if screener is None:
            skipped["screener_not_tracked"] += 1
            continue
        if location_was_rotated(screener[1], pick.loc_y):
            skipped["behind_half_court"] += 1
            continue
        flip = x_sign(screener[0], pick.loc_x)
        seen = {}  # offset -> (distance to hoop, in paint)
        for offset in offsets:
            if not pd.isna(pick.end_frame) and pick.frame + offset > pick.end_frame:
                continue
            handler = position.get((int(pick.frame) + offset, int(pick.main_id)))
            if handler is None or handler[2] > max_pred_error:
                continue
            x, y = flip * handler[0], -handler[1]  # tracking y is the event y negated
            seen[offset] = (float(np.hypot(x - HOOP_XY[0], y - HOOP_XY[1])), _in_paint(x, y))
        if baseline not in seen:
            skipped["no_baseline"] += 1
            continue
        start, touched = seen[baseline][0], False
        for offset in sorted(seen):
            touched = touched or (offset >= 0 and seen[offset][1])
            rows.append((
                pick.action_id, pick.game_id, pick.kind, pick.main_cov, pick.second_cov,
                bool(pick.direct), offset, start, seen[offset][0] - start, touched,
            ))  # fmt: skip
    return pd.DataFrame(rows, columns=CONTAINMENT_COLUMNS), skipped
