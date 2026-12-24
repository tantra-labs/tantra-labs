#!/usr/bin/env python3
"""Reverse-engineering fitter for the Elephant-Club 1m-anchored S/R indicator.

Given 3+ trading sessions of observed TradingView zone coordinates alongside
each day's first 1-minute bar (09:15-09:16 IST) and optional prior-day OHLC
history, this tool evaluates candidate analytical formulas and solves an
exact linear regression over price/range features to identify how the
indicator computes S1/S2/R1/R2 (or green/orange zones).

Usage:
    python3 scripts/reverse_engineer_elephant_club.py --self-test
    python3 scripts/reverse_engineer_elephant_club.py --template > obs.json
    python3 scripts/reverse_engineer_elephant_club.py --input obs.json
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class BarOhlc:
    open: float
    high: float
    low: float
    close: float
    volume: float = 0.0

    @property
    def range(self) -> float:
        return max(0.0, self.high - self.low)

    @property
    def body(self) -> float:
        return abs(self.close - self.open)


@dataclass(frozen=True)
class ObservedZone:
    label: str
    low: float
    high: float

    @property
    def center(self) -> float:
        return 0.5 * (self.low + self.high)

    @property
    def half_width(self) -> float:
        return 0.5 * (self.high - self.low)


@dataclass(frozen=True)
class SessionObservation:
    date: str
    first_1m: BarOhlc
    prev_days: tuple[BarOhlc, ...]
    zones: tuple[ObservedZone, ...]
    atr_1m_14: float | None = None
    atr_daily_14: float | None = None


def _parse_bar(raw: dict[str, Any]) -> BarOhlc:
    return BarOhlc(
        open=float(raw["o"]),
        high=float(raw["h"]),
        low=float(raw["l"]),
        close=float(raw["c"]),
        volume=float(raw.get("v", 0.0)),
    )


def load_observations(path: Path) -> list[SessionObservation]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    out: list[SessionObservation] = []
    for row in payload["sessions"]:
        zones = tuple(
            ObservedZone(
                label=str(z["label"]), low=float(z["low"]), high=float(z["high"])
            )
            for z in row["zones"]
        )
        prev_days = tuple(_parse_bar(p) for p in row.get("prev_days", []))
        out.append(
            SessionObservation(
                date=str(row["date"]),
                first_1m=_parse_bar(row["first_1m"]),
                prev_days=prev_days,
                zones=zones,
                atr_1m_14=float(row["atr_1m_14"])
                if row.get("atr_1m_14") is not None
                else None,
                atr_daily_14=float(row["atr_daily_14"])
                if row.get("atr_daily_14") is not None
                else None,
            )
        )
    return out


def _solve_ridge(
    x_rows: list[list[float]], y_vals: list[float], l2: float = 1e-6
) -> list[float]:
    """Pure-Python normal-equation ridge solver with Gaussian elimination."""
    n_samples = len(x_rows)
    if n_samples == 0:
        return []
    n_feat = len(x_rows[0])
    # Normal matrix A = X^T X + l2 * I, vector b = X^T y
    mat = [[0.0] * (n_feat + 1) for _ in range(n_feat)]
    for i in range(n_feat):
        mat[i][i] = l2
        for r in range(n_samples):
            xi = x_rows[r][i]
            mat[i][n_feat] += xi * y_vals[r]
            for j in range(n_feat):
                mat[i][j] += xi * x_rows[r][j]

    # Partial pivoting Gaussian elimination
    for col in range(n_feat):
        pivot = max(range(col, n_feat), key=lambda r: abs(mat[r][col]))
        mat[col], mat[pivot] = mat[pivot], mat[col]
        diag = mat[col][col]
        if abs(diag) < 1e-12:
            continue
        for j in range(col, n_feat + 1):
            mat[col][j] /= diag
        for r in range(n_feat):
            if r == col:
                continue
            factor = mat[r][col]
            if factor == 0.0:
                continue
            for j in range(col, n_feat + 1):
                mat[r][j] -= factor * mat[col][j]
    return [mat[i][n_feat] for i in range(n_feat)]


def _dot(w: list[float], x: list[float]) -> float:
    return sum(wi * xi for wi, xi in zip(w, x, strict=True))


def _nearest_rank_percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    rank = max(1, min(len(ordered), math.ceil((pct / 100.0) * len(ordered))))
    return ordered[rank - 1]


def _extract_anchor_candidates(obs: SessionObservation) -> dict[str, float]:
    b = obs.first_1m
    cands = {
        "1m_close": b.close,
        "1m_open": b.open,
        "1m_mid": 0.5 * (b.high + b.low),
        "1m_body_mid": 0.5 * (b.open + b.close),
        "1m_hlc3": (b.high + b.low + b.close) / 3.0,
    }
    if obs.prev_days:
        prev = obs.prev_days[-1]
        prev_pivot = (prev.high + prev.low + prev.close) / 3.0
        cands["pdc"] = prev.close
        cands["prev_pivot"] = prev_pivot
        cands["blend_1mC_prevPivot"] = 0.5 * b.close + 0.5 * prev_pivot
        cands["blend_1mO_prevPivot"] = 0.5 * b.open + 0.5 * prev_pivot
    return cands


def _extract_scale_candidates(obs: SessionObservation) -> dict[str, float]:
    b = obs.first_1m
    r1 = max(b.range, 1e-6)
    scales: dict[str, float] = {
        "1m_range": r1,
        "1m_body": max(b.body, 1e-6),
    }
    if obs.atr_1m_14 is not None:
        scales["max(1m_range,atr1m)"] = max(r1, obs.atr_1m_14)
        scales["atr1m_14"] = obs.atr_1m_14
    if obs.prev_days:
        prev = obs.prev_days[-1]
        pdr = max(prev.range, 1e-6)
        scales["prev_day_range"] = pdr
        scales["0.5*(1m_range+pdr)"] = 0.5 * (r1 + pdr)
        scales["gap_abs(1mO-pdc)"] = max(abs(b.open - prev.close), 1e-6)
        scales["sqrt(1m_range*pdr)"] = math.sqrt(r1 * pdr)
    if obs.atr_daily_14 is not None:
        scales["atr_daily_14"] = obs.atr_daily_14
    return scales


def evaluate_hypotheses(observations: list[SessionObservation]) -> dict[str, Any]:
    """Fits anchor+scale multipliers, percentile models, and linear regressions per zone label."""
    labels = sorted({z.label for obs in observations for z in obs.zones})
    results: dict[str, Any] = {"sessions": len(observations), "labels": {}}

    for label in labels:
        paired = []
        for obs in observations:
            match = next((z for z in obs.zones if z.label == label), None)
            if match is not None:
                paired.append((obs, match))
        if not paired:
            continue

        # 1) Test anchor + signed multiplier * scale
        best_analytical: list[dict[str, Any]] = []
        common_anchors = sorted(
            set.intersection(*(set(_extract_anchor_candidates(o)) for o, _ in paired))
        )
        common_scales = sorted(
            set.intersection(*(set(_extract_scale_candidates(o)) for o, _ in paired))
        )

        for a_name in common_anchors:
            for s_name in common_scales:
                ratios = []
                w_ratios = []
                for obs, z in paired:
                    anc = _extract_anchor_candidates(obs)[a_name]
                    scl = _extract_scale_candidates(obs)[s_name]
                    ratios.append((z.center - anc) / scl)
                    w_ratios.append(z.half_width / scl)
                k_est = sum(ratios) / len(ratios)
                w_est = sum(w_ratios) / len(w_ratios)
                errs = []
                w_errs = []
                for obs, z in paired:
                    anc = _extract_anchor_candidates(obs)[a_name]
                    scl = _extract_scale_candidates(obs)[s_name]
                    pred_c = anc + k_est * scl
                    pred_w = w_est * scl
                    errs.append(abs(pred_c - z.center))
                    w_errs.append(abs(pred_w - z.half_width))
                mae_c = sum(errs) / len(errs)
                mae_w = sum(w_errs) / len(w_errs)
                best_analytical.append(
                    {
                        "anchor": a_name,
                        "scale": s_name,
                        "center_mult": round(k_est, 6),
                        "half_width_mult": round(w_est, 6),
                        "center_mae": round(mae_c, 4),
                        "half_width_mae": round(mae_w, 4),
                        "max_center_err": round(max(errs), 4),
                    }
                )
        best_analytical.sort(
            key=lambda item: (
                item["center_mae"] + item["half_width_mae"],
                item["max_center_err"],
            )
        )

        # 2) Test prior-day excursion percentiles anchored on 1m open/close (if prev_days available)
        pct_matches: list[dict[str, Any]] = []
        if all(len(o.prev_days) >= 2 for o, _ in paired):
            for anchor_key in ("1m_open", "1m_close"):
                for pct in range(5, 100, 5):
                    for sign in (-1.0, 1.0):
                        errs = []
                        for obs, z in paired:
                            anc = _extract_anchor_candidates(obs)[anchor_key]
                            excursions = [
                                max(0.0, p.open - p.low)
                                if sign < 0
                                else max(0.0, p.high - p.open)
                                for p in obs.prev_days
                            ]
                            pred = anc + sign * _nearest_rank_percentile(
                                excursions, pct
                            )
                            errs.append(abs(pred - z.center))
                        pct_matches.append(
                            {
                                "anchor": anchor_key,
                                "direction": "down" if sign < 0 else "up",
                                "percentile": pct,
                                "center_mae": round(sum(errs) / len(errs), 4),
                            }
                        )
            pct_matches.sort(key=lambda item: item["center_mae"])

        # 3) Ridge regression for center & half_width
        feat_names = ["bias", "1m_O", "1m_H", "1m_L", "1m_C", "1m_Rng"]
        has_prev = all(len(o.prev_days) >= 1 for o, _ in paired)
        if has_prev:
            feat_names.extend(["PDH", "PDL", "PDC", "PDR"])
        x_mat: list[list[float]] = []
        y_center: list[float] = []
        y_width: list[float] = []
        for obs, z in paired:
            b = obs.first_1m
            row = [1.0, b.open, b.high, b.low, b.close, b.range]
            if has_prev:
                p = obs.prev_days[-1]
                row.extend([p.high, p.low, p.close, p.range])
            x_mat.append(row)
            y_center.append(z.center)
            y_width.append(z.half_width)

        w_center = _solve_ridge(x_mat, y_center)
        w_width = _solve_ridge(x_mat, y_width)
        reg_center_errs = [
            abs(_dot(w_center, x) - y) for x, y in zip(x_mat, y_center, strict=True)
        ]
        reg_width_errs = [
            abs(_dot(w_width, x) - y) for x, y in zip(x_mat, y_width, strict=True)
        ]

        results["labels"][label] = {
            "count": len(paired),
            "top_analytical": best_analytical[:5],
            "top_percentiles": pct_matches[:3],
            "linear_fit": {
                "features": feat_names,
                "center_weights": {
                    k: round(v, 5) for k, v in zip(feat_names, w_center, strict=True)
                },
                "center_mae": round(sum(reg_center_errs) / len(reg_center_errs), 4),
                "half_width_weights": {
                    k: round(v, 5) for k, v in zip(feat_names, w_width, strict=True)
                },
                "half_width_mae": round(sum(reg_width_errs) / len(reg_width_errs), 4),
            },
        }
    return results


def _sample_template() -> dict[str, Any]:
    return {
        "symbol": "NSE:NIFTY50-INDEX",
        "notes": "Fill 3-5 sessions from TradingView (09:15-09:16 1m candle + prev day OHLC + plotted zone high/low).",
        "sessions": [
            {
                "date": "2026-12-22",
                "first_1m": {
                    "o": 24000.0,
                    "h": 24032.0,
                    "l": 23988.0,
                    "c": 24020.0,
                    "v": 150000,
                },
                "prev_days": [
                    {"o": 23910.0, "h": 24040.0, "l": 23880.0, "c": 23995.0, "v": 0},
                ],
                "zones": [
                    {"label": "R2", "low": 24120.0, "high": 24145.0},
                    {"label": "R1", "low": 24075.0, "high": 24098.0},
                    {"label": "S1", "low": 23940.0, "high": 23965.0},
                    {"label": "S2", "low": 23895.0, "high": 23920.0},
                ],
            }
        ],
    }


def _run_self_test() -> int:
    # Plant exact ground-truth formula:
    #   R1 = C_1m + 1.618 * R_1m +/- 0.382 * R_1m
    #   S1 = C_1m - 1.618 * R_1m +/- 0.382 * R_1m
    planted_days = [
        (24000.0, 24035.0, 23990.0, 24022.0, 23900.0, 24050.0, 23870.0, 23980.0),
        (24120.0, 24180.0, 24105.0, 24160.0, 24000.0, 24190.0, 23990.0, 24110.0),
        (23950.0, 23978.0, 23920.0, 23935.0, 24120.0, 24210.0, 23940.0, 23970.0),
        (24200.0, 24260.0, 24185.0, 24245.0, 23950.0, 24220.0, 23910.0, 24180.0),
    ]
    obs_list: list[SessionObservation] = []
    for idx, (o1, h1, l1, c1, po, ph, pl, pc) in enumerate(planted_days):
        r1 = h1 - l1
        hw = 0.382 * r1
        r1_c = c1 + 1.618 * r1
        s1_c = c1 - 1.618 * r1
        obs_list.append(
            SessionObservation(
                date=f"2026-12-0{idx + 1}",
                first_1m=BarOhlc(o1, h1, l1, c1),
                prev_days=(BarOhlc(po, ph, pl, pc),),
                zones=(
                    ObservedZone("R1", r1_c - hw, r1_c + hw),
                    ObservedZone("S1", s1_c - hw, s1_c + hw),
                ),
            )
        )
    report = evaluate_hypotheses(obs_list)
    r1_top = report["labels"]["R1"]["top_analytical"][0]
    s1_top = report["labels"]["S1"]["top_analytical"][0]
    assert r1_top["anchor"] == "1m_close", f"unexpected R1 anchor: {r1_top}"
    assert r1_top["scale"] == "1m_range", f"unexpected R1 scale: {r1_top}"
    assert abs(r1_top["center_mult"] - 1.618) < 1e-4, f"bad R1 mult: {r1_top}"
    assert abs(r1_top["half_width_mult"] - 0.382) < 1e-4, f"bad R1 hw: {r1_top}"
    assert r1_top["center_mae"] < 1e-6, f"nonzero R1 error: {r1_top}"
    assert s1_top["anchor"] == "1m_close" and abs(s1_top["center_mult"] + 1.618) < 1e-4
    print(
        "SELF-TEST PASS: recovered exact 1m_close +/- 1.618 * 1m_range (+/- 0.382 * 1m_range) with MAE=0.0"
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, help="Path to JSON observations file")
    parser.add_argument(
        "--template", action="store_true", help="Print JSON observation template"
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run synthetic formula recovery self-test",
    )
    args = parser.parse_args(argv)

    if args.self_test:
        return _run_self_test()
    if args.template:
        print(json.dumps(_sample_template(), indent=2))
        return 0
    if not args.input:
        parser.error("Provide --input <file>, --template, or --self-test")

    observations = load_observations(args.input)
    report = evaluate_hypotheses(observations)
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
