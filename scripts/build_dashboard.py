#!/usr/bin/env python3
"""Erzeugt dashboard.html ausschliesslich aus data/okr.yaml.

Das Skript validiert die Daten, bricht bei Verstössen mit einer klaren
Fehlermeldung ab und schreibt erst danach das statische HTML.
"""

from __future__ import annotations

import argparse
import html
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Any

try:
    import yaml  # type: ignore[import-untyped]
except ImportError:  # pragma: no cover - PyYAML ist der Normalfall
    yaml = None  # type: ignore[assignment]

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA = ROOT / "data" / "okr.yaml"
DEFAULT_OUTPUT = ROOT / "dashboard.html"

ALLOWED_STATUSES = ("on_track", "at_risk", "off_track", "achieved", "pending")
STATUS_ORDER = {
    "on_track": 0,
    "at_risk": 1,
    "off_track": 2,
    "achieved": 3,
    "pending": 4,
}
WORST_ORDER = {
    "off_track": 0,
    "at_risk": 1,
    "on_track": 2,
    "achieved": 3,
    "pending": 4,
}
STATUS_LABELS = {
    "on_track": "auf Kurs",
    "at_risk": "gefährdet",
    "off_track": "nicht auf Kurs",
    "achieved": "erfüllt",
    "pending": "offen",
}
MONTHS_DE = (
    "Januar",
    "Februar",
    "März",
    "April",
    "Mai",
    "Juni",
    "Juli",
    "August",
    "September",
    "Oktober",
    "November",
    "Dezember",
)
REQUIRED_KR_FIELDS = (
    "id",
    "objective",
    "title",
    "description",
    "unit",
    "basis",
    "baseline_value",
    "baseline_year",
    "baseline_derived",
    "target_value",
    "target_year",
    "target_derived",
    "current_value",
    "data_year",
    "source_url",
    "status_rule",
    "status",
    "updated",
    "notes",
)
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
MONTH_RE = re.compile(r"^\d{4}-\d{2}$")
KR_ID_RE = re.compile(r"^KR-(\d+)\.(\d+)$")
RULE_RE = re.compile(r"^Regel\s+([ABCD])\b")


class ValidationError(Exception):
    """Daten oder YAML verletzen das Schema."""


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _as_float(value: Any) -> float | None:
    if _is_number(value):
        return float(value)
    return None


# ---------------------------------------------------------------------------
# YAML laden (PyYAML ist Pflichtabhängigkeit)
# ---------------------------------------------------------------------------


def load_data(path: Path) -> dict[str, Any]:
    if yaml is None:
        raise ValidationError("PyYAML fehlt: pip install pyyaml")
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise ValidationError(f"Datenquelle nicht lesbar: {path} ({exc})") from exc
    try:
        data = yaml.safe_load(text)
    except Exception as exc:  # PyYAML meldet eigene Fehlertypen
        raise ValidationError(f"YAML nicht lesbar: {exc}") from exc
    if not isinstance(data, dict):
        raise ValidationError("YAML-Wurzel muss eine Map sein.")
    return data


# ---------------------------------------------------------------------------
# Validierung
# ---------------------------------------------------------------------------


def _require_str(
    container: dict[str, Any], field: str, context: str, errors: list[str]
) -> str | None:
    value = container.get(field)
    if not isinstance(value, str) or not value.strip():
        errors.append(f"{context}: '{field}' muss ein nicht-leerer String sein.")
        return None
    return value


def validate(data: dict[str, Any]) -> None:
    errors: list[str] = []

    if data.get("schema_version") != 1:
        errors.append("schema_version muss 1 sein.")

    meta = data.get("meta")
    if not isinstance(meta, dict):
        raise ValidationError("meta fehlt oder ist keine Map.")

    data_year = meta.get("data_year")
    if not isinstance(data_year, int) or isinstance(data_year, bool):
        errors.append("meta.data_year muss eine Ganzzahl sein.")
        data_year = None

    vintage = _require_str(meta, "data_vintage", "meta", errors)
    if vintage is not None and not DATE_RE.match(vintage):
        errors.append("meta.data_vintage muss das Format YYYY-MM-DD haben.")
    next_update = _require_str(meta, "next_update", "meta", errors)
    if next_update is not None and not MONTH_RE.match(next_update):
        errors.append("meta.next_update muss das Format YYYY-MM haben.")

    sources = meta.get("sources")
    if not isinstance(sources, dict) or not sources:
        errors.append("meta.sources muss eine nicht-leere Map sein.")
        sources = {}
    for key, url in sources.items():
        if not isinstance(key, str) or not isinstance(url, str) or not url.startswith("http"):
            errors.append(f"meta.sources.{key}: ungültige Quelle.")

    context = meta.get("context")
    if context is not None:
        if not isinstance(context, dict):
            errors.append("meta.context muss eine Map sein.")
        elif "per_capita_t_co2eq" in context and not _is_number(context["per_capita_t_co2eq"]):
            errors.append("meta.context.per_capita_t_co2eq muss eine Zahl sein.")

    objectives = data.get("objectives")
    if not isinstance(objectives, list) or not objectives:
        errors.append("objectives muss eine nicht-leere Liste sein.")
        objectives = []

    objective_ids: set[str] = set()
    for index, objective in enumerate(objectives):
        if not isinstance(objective, dict):
            errors.append(f"objectives[{index}] muss eine Map sein.")
            continue
        oid = _require_str(objective, "id", f"objectives[{index}]", errors)
        if oid is not None:
            if oid in objective_ids:
                errors.append(f"Objective-ID doppelt: {oid}.")
            objective_ids.add(oid)
        _require_str(objective, "title", f"objective {oid or index}", errors)
        status = objective.get("status")
        if status not in ALLOWED_STATUSES:
            errors.append(f"objective {oid or index}: unerlaubter Status '{status}'.")

    krs = data.get("krs")
    if not isinstance(krs, list) or not krs:
        errors.append("krs muss eine nicht-leere Liste sein.")
        krs = []

    seen_ids: set[str] = set()
    for index, kr in enumerate(krs):
        if not isinstance(kr, dict):
            errors.append(f"krs[{index}] muss eine Map sein.")
            continue

        raw_id = kr.get("id")
        kid = raw_id if isinstance(raw_id, str) else f"krs[{index}]"
        for field in REQUIRED_KR_FIELDS:
            if field not in kr:
                errors.append(f"{kid}: Pflichtfeld '{field}' fehlt.")

        if not isinstance(raw_id, str) or not KR_ID_RE.fullmatch(raw_id):
            errors.append(f"{kid}: id muss dem Muster KR-<O>.<n> entsprechen.")
        elif raw_id in seen_ids:
            errors.append(f"KR-ID doppelt: {raw_id}.")
        else:
            seen_ids.add(raw_id)

        objective = kr.get("objective")
        if not isinstance(objective, str) or objective not in objective_ids:
            errors.append(f"{kid}: objective verweist auf kein vorhandenes Objective.")
        elif isinstance(raw_id, str) and KR_ID_RE.fullmatch(raw_id):
            match = KR_ID_RE.fullmatch(raw_id)
            assert match is not None
            if objective != f"O{match.group(1)}":
                errors.append(f"{kid}: objective '{objective}' passt nicht zur KR-ID.")

        status = kr.get("status")
        if status not in ALLOWED_STATUSES:
            errors.append(f"{kid}: unerlaubter Status '{status}'.")

        rule_text = _require_str(kr, "status_rule", kid, errors)
        rule = None
        if rule_text is not None:
            match = RULE_RE.match(rule_text)
            if match is None:
                errors.append(f"{kid}: status_rule muss mit 'Regel A|B|C|D' beginnen.")
            else:
                rule = match.group(1)

        for field in ("title", "description", "unit", "basis", "notes"):
            _require_str(kr, field, kid, errors)

        source_url = _require_str(kr, "source_url", kid, errors)
        if source_url is not None and not source_url.startswith("http"):
            errors.append(f"{kid}: source_url muss eine URL sein.")

        source_key = kr.get("source_key_data")
        if source_key is not None:
            if not isinstance(source_key, str):
                errors.append(f"{kid}: source_key_data muss ein String sein.")
            elif source_key not in sources:
                errors.append(f"{kid}: source_key_data '{source_key}' fehlt in meta.sources.")

        source_url_data = kr.get("source_url_data")
        if source_url_data is not None:
            if not isinstance(source_url_data, str) or not source_url_data.startswith("http"):
                errors.append(f"{kid}: source_url_data muss eine URL sein.")

        baseline = kr.get("baseline_value")
        target = kr.get("target_value")
        current = kr.get("current_value")

        if baseline is None:
            if rule != "C":
                errors.append(f"{kid}: baseline_value fehlt.")
        elif not _is_number(baseline):
            errors.append(f"{kid}: baseline_value muss eine Zahl oder null sein.")

        if not _is_number(target):
            errors.append(f"{kid}: target_value muss eine Zahl sein.")

        if current is not None and not _is_number(current):
            errors.append(f"{kid}: current_value muss eine Zahl oder null sein.")

        base_number = _as_float(baseline)
        target_number = _as_float(target)
        if base_number is not None and target_number is not None:
            if abs(target_number - base_number) < 1e-12:
                errors.append(f"{kid}: target_value darf nicht gleich baseline_value sein.")
            elif rule == "D" and target_number <= base_number:
                errors.append(f"{kid}: Regel D verlangt target_value > baseline_value.")

        baseline_year = kr.get("baseline_year")
        if baseline_year is None:
            if baseline is not None:
                errors.append(f"{kid}: baseline_year fehlt.")
        elif not isinstance(baseline_year, int) or isinstance(baseline_year, bool):
            errors.append(f"{kid}: baseline_year muss eine Ganzzahl oder null sein.")

        target_year = kr.get("target_year")
        if not isinstance(target_year, int) or isinstance(target_year, bool):
            errors.append(f"{kid}: target_year muss eine Ganzzahl sein.")

        for field in ("baseline_derived", "target_derived"):
            if not isinstance(kr.get(field), bool):
                errors.append(f"{kid}: {field} muss true oder false sein.")

        kr_data_year = kr.get("data_year")
        if not isinstance(kr_data_year, int) or isinstance(kr_data_year, bool):
            errors.append(f"{kid}: data_year muss eine Ganzzahl sein.")
        elif data_year is not None and kr_data_year != data_year:
            errors.append(
                f"{kid}: data_year {kr_data_year} ist inkonsistent zu meta.data_year {data_year}."
            )

        pct = kr.get("current_pct_vs_1990")
        if pct is not None and not _is_number(pct):
            errors.append(f"{kid}: current_pct_vs_1990 muss eine Zahl oder null sein.")

        updated = _require_str(kr, "updated", kid, errors)
        if updated is not None and not DATE_RE.match(updated):
            errors.append(f"{kid}: updated muss das Format YYYY-MM-DD haben.")

        if "manual_tracking" in kr and not isinstance(kr["manual_tracking"], bool):
            errors.append(f"{kid}: manual_tracking muss true oder false sein.")

        milestones = kr.get("milestones")
        if milestones is not None:
            if not isinstance(milestones, list):
                errors.append(f"{kid}: milestones muss eine Liste sein.")
            else:
                for m_index, milestone in enumerate(milestones):
                    if not isinstance(milestone, dict):
                        errors.append(f"{kid}: milestones[{m_index}] muss eine Map sein.")
                        continue
                    if not isinstance(milestone.get("year"), int) or isinstance(
                        milestone.get("year"), bool
                    ):
                        errors.append(f"{kid}: milestones[{m_index}].year muss eine Ganzzahl sein.")
                    if not _is_number(milestone.get("value")):
                        errors.append(f"{kid}: milestones[{m_index}].value muss eine Zahl sein.")
                    if not isinstance(milestone.get("derived"), bool):
                        errors.append(
                            f"{kid}: milestones[{m_index}].derived muss true oder false sein."
                        )
                    if not isinstance(milestone.get("note"), str):
                        errors.append(f"{kid}: milestones[{m_index}].note muss ein String sein.")

        history = kr.get("history")
        if history is not None:
            if not isinstance(history, list):
                errors.append(f"{kid}: history muss eine Liste sein.")
            else:
                previous_year: int | None = None
                for h_index, point in enumerate(history):
                    if not isinstance(point, dict):
                        errors.append(f"{kid}: history[{h_index}] muss eine Map sein.")
                        continue
                    year = point.get("year")
                    if not isinstance(year, int) or isinstance(year, bool):
                        errors.append(f"{kid}: history[{h_index}].year muss eine Ganzzahl sein.")
                        year = None
                    if not _is_number(point.get("value")):
                        errors.append(f"{kid}: history[{h_index}].value muss eine Zahl sein.")
                    if year is not None:
                        if previous_year is not None and year <= previous_year:
                            errors.append(
                                f"{kid}: history-Jahre müssen streng aufsteigend sein "
                                f"({previous_year} → {year})."
                            )
                        previous_year = year

        history_source = kr.get("history_source")
        if history_source is not None:
            if not isinstance(history_source, str):
                errors.append(f"{kid}: history_source muss ein String sein.")
            elif history_source not in sources:
                errors.append(f"{kid}: history_source '{history_source}' fehlt in meta.sources.")

        history_derived = kr.get("history_derived")
        if history_derived is not None and not isinstance(history_derived, bool):
            errors.append(f"{kid}: history_derived muss true oder false sein.")

        computed = rule_status(kr)
        if computed is not None and status in ("on_track", "at_risk", "off_track"):
            if computed != status:
                errors.append(
                    f"{kid}: status '{status}' passt nicht zu Regel {rule} — "
                    f"berechnet '{computed}'."
                )

    for objective in objectives:
        if not isinstance(objective, dict) or not isinstance(objective.get("id"), str):
            continue
        oid = objective["id"]
        statuses = [
            kr["status"]
            for kr in krs
            if isinstance(kr, dict)
            and kr.get("objective") == oid
            and kr.get("status") in ALLOWED_STATUSES
        ]
        if statuses:
            expected = aggregate_status(statuses)
            if objective.get("status") != expected:
                errors.append(
                    f"objective {oid}: status '{objective.get('status')}' ist nicht der "
                    f"schlechteste KR-Status '{expected}'."
                )

    if errors:
        raise ValidationError(
            "Validierung fehlgeschlagen:\n- " + "\n- ".join(errors)
        )


# ---------------------------------------------------------------------------
# Auswertung
# ---------------------------------------------------------------------------


def aggregate_status(statuses: list[str]) -> str:
    active = [status for status in statuses if status != "pending"]
    if not active:
        return "pending"
    return min(active, key=lambda status: WORST_ORDER.get(status, 99))


def rule_of(kr: dict[str, Any]) -> str | None:
    match = RULE_RE.match(str(kr.get("status_rule", "")))
    return match.group(1) if match else None


def rule_status(kr: dict[str, Any]) -> str | None:
    """Leitet den Status für Regel A/D aus den Zahlenfeldern ab.

    Konvention: at_risk-Band = Pfadwert × 1.05 (Regel A) bzw. × 0.95 (Regel D).
    Regeln B und C sind aus den Feldern nicht berechenbar (None).
    """
    rule = rule_of(kr)
    if rule not in ("A", "D"):
        return None
    baseline = _as_float(kr.get("baseline_value"))
    target = _as_float(kr.get("target_value"))
    current = _as_float(kr.get("current_value"))
    baseline_year = kr.get("baseline_year")
    target_year = kr.get("target_year")
    data_year = kr.get("data_year")
    if (
        baseline is None
        or target is None
        or current is None
        or not isinstance(baseline_year, int)
        or not isinstance(target_year, int)
        or not isinstance(data_year, int)
        or target_year == baseline_year
    ):
        return None
    fraction = (data_year - baseline_year) / (target_year - baseline_year)
    path = baseline + (target - baseline) * fraction
    if rule == "A":
        if current <= path:
            return "on_track"
        if current <= path * 1.05:
            return "at_risk"
        return "off_track"
    if current >= path:
        return "on_track"
    if current >= path * 0.95:
        return "at_risk"
    return "off_track"


def progress(kr: dict[str, Any]) -> tuple[float | None, bool]:
    if kr.get("status") == "achieved":
        return 100.0, False
    baseline = _as_float(kr.get("baseline_value"))
    current = _as_float(kr.get("current_value"))
    target = _as_float(kr.get("target_value"))
    if baseline is None or current is None or target is None:
        return None, False
    if rule_of(kr) == "D":
        raw = (current - baseline) / (target - baseline) * 100.0
    elif target < baseline:
        raw = (baseline - current) / (baseline - target) * 100.0
    elif target > baseline:
        # Deckel-KR (z. B. KR-5.1): Ziel liegt über der Baseline.
        raw = 100.0 if current <= target else 0.0
    else:
        return None, False
    return max(0.0, min(100.0, raw)), raw > 100.0


def target_operator(kr: dict[str, Any]) -> str:
    if rule_of(kr) == "D":
        return "≥"
    baseline = _as_float(kr.get("baseline_value"))
    target = _as_float(kr.get("target_value"))
    if baseline is None or target is None:
        return "≥"
    if target > baseline:
        return "≤"
    if str(kr.get("unit", "")).startswith("%"):
        return "≥"
    return "≤"


# ---------------------------------------------------------------------------
# Formatierung
# ---------------------------------------------------------------------------


def esc(value: Any) -> str:
    return html.escape("" if value is None else str(value))


def fmt_number(value: Any) -> str:
    if value is None or isinstance(value, bool):
        return "—"
    number = _as_float(value)
    if number is None:
        return "—"
    if number == 0:
        return "0"
    return f"{number:.6g}".replace("-", "−")


def fmt_pct(value: Any) -> str:
    number = _as_float(value)
    if number is None:
        return "—"
    return f"{number:.1f} %".replace("-", "−")


def fmt_date(iso: str) -> str:
    try:
        return date.fromisoformat(iso).strftime("%d.%m.%Y")
    except ValueError:
        return iso


def fmt_month(value: str) -> str:
    match = MONTH_RE.match(value)
    if match is None:
        return value
    month = int(value.split("-")[1])
    if 1 <= month <= 12:
        return f"{MONTHS_DE[month - 1]} {value.split('-')[0]}"
    return value


CHART_WIDTH = 340
CHART_HEIGHT = 150
CHART_LEFT = 40
CHART_RIGHT = 10
CHART_TOP = 12
CHART_BOTTOM = 24


def history_points(kr: dict[str, Any]) -> list[tuple[int, float]] | None:
    """Gibt die gültigen Jahreswerte einer KR-Historie zurück (oder None)."""
    history = kr.get("history")
    if not isinstance(history, list):
        return None
    points: list[tuple[int, float]] = []
    for point in history:
        if not isinstance(point, dict):
            continue
        year = point.get("year")
        value = _as_float(point.get("value"))
        if isinstance(year, int) and not isinstance(year, bool) and value is not None:
            points.append((year, value))
    return points if len(points) >= 2 else None


def render_history_chart(kr: dict[str, Any], sources: dict[str, Any]) -> str:
    """Rendert eine statische SVG-Grafik: idealer Pfad vs. realer Verlauf."""
    points = history_points(kr)
    baseline = _as_float(kr.get("baseline_value"))
    target = _as_float(kr.get("target_value"))
    baseline_year = kr.get("baseline_year")
    target_year = kr.get("target_year")
    if (
        points is None
        or baseline is None
        or target is None
        or not isinstance(baseline_year, int)
        or not isinstance(target_year, int)
        or target_year <= baseline_year
    ):
        return ""

    x_min = min(baseline_year, points[0][0])
    x_max = max(target_year, points[-1][0])
    if x_max <= x_min:
        return ""

    values = [value for _, value in points] + [baseline, target]
    y_min = min(values)
    y_max = max(values)
    if abs(y_max - y_min) < 1e-9:
        return ""
    padding = (y_max - y_min) * 0.08
    # Unter null nur auffüllen, wenn die Daten wirklich negativ sind; sonst
    # beginnt die Achse an der Nulllinie (kein toter Raum unter null).
    lo = y_min - padding if y_min < 0 else 0.0
    hi = y_max + padding if y_max > 0 else 0.0

    inner_width = CHART_WIDTH - CHART_LEFT - CHART_RIGHT
    inner_height = CHART_HEIGHT - CHART_TOP - CHART_BOTTOM

    def x_pos(year: float) -> float:
        return CHART_LEFT + (year - x_min) / (x_max - x_min) * inner_width

    def y_pos(value: float) -> float:
        return CHART_TOP + (hi - value) / (hi - lo) * inner_height

    real_points = " ".join(
        f"{x_pos(year):.1f},{y_pos(value):.1f}" for year, value in points
    )
    base_x, base_y = x_pos(baseline_year), y_pos(baseline)
    target_x, target_y = x_pos(target_year), y_pos(target)

    zero_line = ""
    y_labels: list[tuple[float, str]] = [
        (y_pos(y_max), fmt_number(y_max)),
        (y_pos(y_min), fmt_number(y_min)),
    ]
    if lo < 0 < hi:
        zero_y = y_pos(0)
        zero_line = (
            f'<line class="zero" x1="{CHART_LEFT}" y1="{zero_y:.1f}" '
            f'x2="{CHART_WIDTH - CHART_RIGHT}" y2="{zero_y:.1f}"/>'
        )
        if all(abs(zero_y - label_y) > 8 for label_y, _ in y_labels):
            y_labels.append((zero_y, "0"))

    y_label_html = "".join(
        f'<text class="y-label" x="2" y="{label_y + 3:.1f}">{esc(label)}</text>'
        for label_y, label in y_labels
    )

    tick_years = [x_min]
    midpoint = int(round((x_min + x_max) / 2 / 10) * 10)
    if x_min + 10 < midpoint < x_max - 10:
        tick_years.append(midpoint)
    tick_years.append(x_max)
    x_label_html = "".join(
        f'<text class="x-label" x="{x_pos(year):.1f}" y="{CHART_HEIGHT - 6}" '
        f'text-anchor="middle">{year}</text>'
        for year in tick_years
    )

    data_year = kr.get("data_year")
    current = next(
        (point for point in points if point[0] == data_year),
        points[-1],
    )
    current_dot = (
        f'<circle class="chart-current" cx="{x_pos(current[0]):.1f}" '
        f'cy="{y_pos(current[1]):.1f}" r="3.4">'
        f"<title>{esc(current[0])}: {esc(fmt_number(current[1]))} {esc(kr.get('unit'))}</title>"
        "</circle>"
    )

    target_label_y = target_y - 7 if target_y > CHART_TOP + 12 else target_y + 12
    target_label = (
        f'<circle class="target-dot" cx="{target_x:.1f}" cy="{target_y:.1f}" r="3"/>'
        f'<text class="target-label" x="{target_x - 5:.1f}" y="{target_label_y:.1f}" '
        f'text-anchor="end">Ziel {target_year}</text>'
    )

    history_source = kr.get("history_source")
    source_url = sources.get(history_source) if isinstance(history_source, str) else None
    if isinstance(history_source, str) and isinstance(source_url, str):
        source_html = f'<a href="{esc(source_url)}">{esc(history_source)}</a>'
    else:
        source_html = esc(history_source or "Q-INV")
    mark = dagger(kr.get("history_derived"))
    legend = f"""
      <div class="chart-legend">
        <span><svg class="chart-key" viewBox="0 0 18 8" aria-hidden="true"><line class="ideal" x1="1" y1="4" x2="17" y2="4"/></svg>idealer Pfad</span>
        <span><svg class="chart-key" viewBox="0 0 18 8" aria-hidden="true"><line class="real" x1="1" y1="4" x2="17" y2="4"/></svg>realer Verlauf{mark}</span>
      </div>"""

    return f"""
    <figure class="chart">
      {legend}
      <svg class="chart-svg" viewBox="0 0 {CHART_WIDTH} {CHART_HEIGHT}" role="img" aria-label="Jahresverlauf {esc(kr.get('id'))}: realer Verlauf und idealer Pfad bis Ziel {target_year}">
        <line class="axis" x1="{CHART_LEFT}" y1="{CHART_TOP}" x2="{CHART_LEFT}" y2="{CHART_HEIGHT - CHART_BOTTOM}"/>
        <line class="axis" x1="{CHART_LEFT}" y1="{CHART_HEIGHT - CHART_BOTTOM}" x2="{CHART_WIDTH - CHART_RIGHT}" y2="{CHART_HEIGHT - CHART_BOTTOM}"/>
        {zero_line}
        <line class="ideal" x1="{base_x:.1f}" y1="{base_y:.1f}" x2="{target_x:.1f}" y2="{target_y:.1f}" stroke-dasharray="5 4"/>
        <polyline class="real" points="{real_points}"/>
        {current_dot}
        {target_label}
        {y_label_html}
        {x_label_html}
      </svg>
      <figcaption class="chart-note">Jahresreihe {points[0][0]}–{points[-1][0]} · {source_html}</figcaption>
    </figure>
    """


def source_key(sources: dict[str, Any], url: Any) -> str | None:
    for key, value in sources.items():
        if value == url:
            return key
    return None


def dagger(flag: Any) -> str:
    if flag:
        return ' <span class="dag" title="abgeleiteter Wert">†</span>'
    return ""


def badge(status: str) -> str:
    label = STATUS_LABELS.get(status, status)
    return (
        f'<span class="badge {esc(status)}">'
        f'<span class="dot" aria-hidden="true"></span>{esc(label)}</span>'
    )


# ---------------------------------------------------------------------------
# HTML
# ---------------------------------------------------------------------------


CSS = """
:root {
  --bg: #f3f5f7;
  --card: #ffffff;
  --ink: #1f2328;
  --muted: #5b6570;
  --line: #d9e0e6;
  --accent: #0b6bcb;
  --green: #1a7f37;
  --green-bg: #e6f4ea;
  --yellow: #8a6100;
  --yellow-bg: #fff4ce;
  --red: #b42318;
  --red-bg: #fde8e7;
  --blue: #0b5cad;
  --blue-bg: #e5f0fb;
  --grey: #5b6570;
  --grey-bg: #eceff2;
  --radius: 12px;
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  background: var(--bg);
  color: var(--ink);
  line-height: 1.55;
  font-size: 16px;
}
a { color: var(--accent); text-decoration: none; }
a:hover { text-decoration: underline; }
.page { max-width: 1180px; margin: 0 auto; padding: 28px 20px 56px; }
.page-head {
  background: var(--card);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  padding: 28px;
  box-shadow: 0 1px 2px rgba(16, 24, 40, 0.04);
}
.brandline {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  align-items: baseline;
  justify-content: space-between;
  color: var(--muted);
  font-size: 0.82rem;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}
.brand { font-weight: 700; color: var(--ink); letter-spacing: 0.08em; }
h1 {
  margin: 10px 0 6px;
  font-size: clamp(1.6rem, 3.2vw, 2.35rem);
  line-height: 1.18;
  letter-spacing: -0.015em;
}
.lede { margin: 0 0 18px; color: var(--muted); max-width: 70ch; }
.status-row { display: flex; align-items: center; gap: 12px; margin: 14px 0 20px; }
.status-label { color: var(--muted); font-size: 0.8rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em; }
.kpis {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12px;
  margin: 0 0 18px;
}
.kpi {
  border: 1px solid var(--line);
  border-left: 4px solid var(--accent);
  border-radius: 10px;
  padding: 12px 14px;
  background: #fbfcfd;
}
.kpi-label { display: block; color: var(--muted); font-size: 0.72rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; }
.kpi-value { display: block; font-size: 1.35rem; font-weight: 700; margin-top: 2px; }
.kpi-sub { display: block; color: var(--muted); font-size: 0.78rem; }
.meta-line { margin: 4px 0; color: var(--muted); font-size: 0.86rem; }
.legend { margin: 8px 0 0; color: var(--muted); font-size: 0.8rem; }
.objective { margin-top: 34px; }
.obj-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 18px;
  border-bottom: 2px solid var(--line);
  padding-bottom: 10px;
}
.obj-id { margin: 0; color: var(--muted); font-size: 0.78rem; font-weight: 700; letter-spacing: 0.08em; }
h2 { margin: 2px 0 0; font-size: 1.35rem; line-height: 1.25; }
.obj-counts { display: flex; flex-wrap: wrap; gap: 8px 16px; margin: 10px 0 16px; color: var(--muted); font-size: 0.82rem; }
.obj-counts .count { display: inline-flex; align-items: center; gap: 6px; }
.obj-counts .count::before { content: ""; width: 7px; height: 7px; border-radius: 50%; background: currentColor; }
.obj-counts .count.on_track { color: var(--green); }
.obj-counts .count.at_risk { color: var(--yellow); }
.obj-counts .count.off_track { color: var(--red); }
.obj-counts .count.achieved { color: var(--blue); }
.obj-counts .count.pending { color: var(--grey); }
.cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(330px, 1fr)); gap: 16px; }
.kr-card {
  background: var(--card);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  padding: 18px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.kr-top { display: flex; align-items: flex-start; justify-content: space-between; gap: 12px; }
.kr-id { margin: 0; color: var(--muted); font-size: 0.74rem; font-weight: 700; letter-spacing: 0.08em; }
h3 { margin: 2px 0 0; font-size: 1rem; line-height: 1.35; }
.kr-meta { margin: 0; color: var(--muted); font-size: 0.8rem; }
.values { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; margin: 0; }
.values div { min-width: 0; }
.values dt { color: var(--muted); font-size: 0.68rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.04em; }
.values dd { margin: 1px 0 0; font-weight: 650; font-size: 0.95rem; }
.values small { display: block; color: var(--muted); font-weight: 400; font-size: 0.72rem; }
.dag { color: #8a6100; font-weight: 700; cursor: help; }
.progress { margin-top: 2px; }
.track { height: 11px; background: var(--grey-bg); border-radius: 999px; overflow: hidden; }
.fill { height: 100%; border-radius: 999px; background: var(--accent); }
.fill.on_track { background: var(--green); }
.fill.at_risk { background: #bf8700; }
.fill.off_track { background: var(--red); }
.fill.achieved { background: var(--blue); }
.fill.pending { background: var(--grey); }
.scale { display: flex; justify-content: space-between; gap: 8px; margin-top: 4px; color: var(--muted); font-size: 0.68rem; }
.scale .current { color: var(--ink); font-weight: 700; }
.progress-label { margin: 2px 0 0; text-align: right; color: var(--muted); font-size: 0.74rem; font-weight: 600; }
.muted { color: var(--muted); font-size: 0.8rem; margin: 0; }
.chart { margin: 0; }
.chart-svg { display: block; width: 100%; height: auto; overflow: visible; }
.chart .axis { stroke: var(--line); stroke-width: 1; }
.chart .zero { stroke: #9aa4ae; stroke-width: 1; stroke-dasharray: 2 3; }
.chart .ideal { stroke: #8a6100; stroke-width: 1.6; stroke-dasharray: 5 4; fill: none; }
.chart .real { stroke: var(--accent); stroke-width: 2.2; fill: none; stroke-linejoin: round; stroke-linecap: round; }
.chart .target-dot { fill: var(--ink); }
.chart .chart-current { fill: var(--red); stroke: var(--card); stroke-width: 1.5; }
.chart text { fill: var(--muted); font-size: 9px; }
.chart .target-label { fill: var(--ink); font-size: 9px; font-weight: 700; }
.chart-legend { display: flex; flex-wrap: wrap; gap: 4px 14px; margin: 0 0 2px; color: var(--muted); font-size: 0.72rem; }
.chart-legend span { display: inline-flex; align-items: center; gap: 5px; }
.chart-key { width: 18px; height: 8px; }
.chart-note { margin: 2px 0 0; color: var(--muted); font-size: 0.68rem; }
.sources { display: flex; flex-wrap: wrap; gap: 6px 14px; margin: 0; padding-top: 10px; border-top: 1px dashed var(--line); font-size: 0.78rem; }
.sources span { color: var(--muted); }
.updated { margin: 0; color: var(--muted); font-size: 0.74rem; }
details { border-top: 1px solid var(--line); padding-top: 8px; font-size: 0.8rem; }
summary { cursor: pointer; color: var(--accent); font-weight: 600; }
details p { margin: 8px 0 4px; }
details ul { margin: 4px 0 0; padding-left: 18px; color: var(--muted); }
.badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 3px 9px;
  border-radius: 999px;
  font-size: 0.76rem;
  font-weight: 700;
  white-space: nowrap;
}
.badge .dot { width: 7px; height: 7px; border-radius: 50%; background: currentColor; }
.badge.on_track { color: var(--green); background: var(--green-bg); }
.badge.at_risk { color: var(--yellow); background: var(--yellow-bg); }
.badge.off_track { color: var(--red); background: var(--red-bg); }
.badge.achieved { color: var(--blue); background: var(--blue-bg); }
.badge.pending { color: var(--grey); background: var(--grey-bg); }
.page-foot { margin-top: 40px; padding-top: 14px; border-top: 1px solid var(--line); color: var(--muted); font-size: 0.78rem; }
@media (max-width: 760px) {
  .kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .values { grid-template-columns: 1fr; }
  .obj-head { flex-direction: column; }
  .page { padding: 16px 12px 40px; }
  .page-head { padding: 20px; }
}
"""


def render_header(data: dict[str, Any], sources: dict[str, Any]) -> str:
    meta = data["meta"]
    krs: list[dict[str, Any]] = data["krs"]
    overall = aggregate_status([kr["status"] for kr in krs])
    kr11 = next((kr for kr in krs if kr.get("id") == "KR-1.1"), None)
    kr12 = next((kr for kr in krs if kr.get("id") == "KR-1.2"), None)
    context = meta.get("context") if isinstance(meta.get("context"), dict) else {}

    gap: float | None = None
    if kr11 is not None:
        current = _as_float(kr11.get("current_value"))
        target = _as_float(kr11.get("target_value"))
        if current is not None and target is not None:
            gap = current - target

    per_capita = context.get("per_capita_t_co2eq")
    q_inv = sources.get("Q-INV", "https://www.bafu.admin.ch/de/treibhausgasinventar")

    def pct_text(kr: dict[str, Any] | None) -> str:
        if kr is None:
            return "—"
        return f"{fmt_pct(kr.get('current_pct_vs_1990'))} ggü. 1990"

    gap_html = "—"
    if gap is not None:
        gap_html = f"~{fmt_number(round(gap, 1))} Mt" + dagger(True)

    return f"""
<header class="page-head">
  <div class="brandline">
    <span class="brand">klima-okr</span>
    <span>Vintage {esc(fmt_date(str(meta.get('data_vintage', ''))))} · Datenjahr {esc(meta.get('data_year', ''))}</span>
  </div>
  <h1>Schweiz auf dem Weg zum Netto-Null-Ziel 2050</h1>
  <p class="lede">OKR-Dashboard zu den Schweizer Klimazielen 2030, 2035, 2040 und 2050 — Status, Pfad und offene Rechenproben.</p>
  <div class="status-row">
    <span class="status-label">Gesamtstatus</span>
    {badge(overall)}
  </div>
  <div class="kpis">
    <div class="kpi">
      <span class="kpi-label">THG brutto {esc(meta.get('data_year', ''))}</span>
      <span class="kpi-value">{fmt_number(kr11.get('current_value') if kr11 else None)} Mt</span>
      <span class="kpi-sub">{pct_text(kr11)}</span>
    </div>
    <div class="kpi">
      <span class="kpi-label">THG netto {esc(meta.get('data_year', ''))}</span>
      <span class="kpi-value">{fmt_number(kr12.get('current_value') if kr12 else None)} Mt</span>
      <span class="kpi-sub">{pct_text(kr12)}</span>
    </div>
    <div class="kpi">
      <span class="kpi-label">Pro Kopf {esc(context.get('per_capita_year', meta.get('data_year', '')))}</span>
      <span class="kpi-value">{fmt_number(per_capita)} t</span>
      <span class="kpi-sub">CO2eq pro Person</span>
    </div>
    <div class="kpi">
      <span class="kpi-label">Lücke 2030</span>
      <span class="kpi-value">{gap_html}</span>
      <span class="kpi-sub">bis zum −50 %-Ziel</span>
    </div>
  </div>
  <p class="meta-line">Datenjahr {esc(meta.get('data_year', ''))} = Publikationsjahr {int(meta.get('data_year', 0)) + 2} − 2 · Nächstes Update: {esc(fmt_month(str(meta.get('next_update', ''))))} · <a href="{esc(q_inv)}">Q-INV · THG-Inventar</a></p>
  <p class="legend"><span class="dag">†</span> abgeleiteter Wert (Rechnung aus amtlichen Zahlen). Status «at_risk» = bis 5 % über dem linearen Pfad (Konvention).</p>
</header>
"""


def render_card(kr: dict[str, Any], sources: dict[str, Any]) -> str:
    kid = str(kr["id"])
    anchor = kid.lower().replace(".", "-")
    status = str(kr["status"])
    baseline = kr.get("baseline_value")
    target = kr.get("target_value")
    current = kr.get("current_value")
    baseline_year = kr.get("baseline_year")
    target_year = kr.get("target_year")
    data_year = kr.get("data_year")
    operator = target_operator(kr)

    baseline_label = f"Baseline {baseline_year}" if baseline_year else "Baseline"
    target_label = f"Ziel {target_year}"
    current_label = f"Ist {data_year}"

    current_sub = ""
    if _is_number(kr.get("current_pct_vs_1990")):
        current_sub = f"<small>{fmt_pct(kr['current_pct_vs_1990'])} ggü. 1990</small>"

    values_html = f"""
    <dl class="values">
      <div><dt>{esc(baseline_label)}</dt><dd>{fmt_number(baseline)}{dagger(kr.get('baseline_derived'))}</dd></div>
      <div><dt>{esc(current_label)}</dt><dd>{fmt_number(current)}{current_sub}</dd></div>
      <div><dt>{esc(target_label)}</dt><dd>{esc(operator)} {fmt_number(target)}{dagger(kr.get('target_derived'))}</dd></div>
    </dl>
    """

    pct, exceeded = progress(kr)
    if pct is None:
        progress_html = '<p class="muted">Noch kein Ist-Wert für den Fortschritt (Fenster bzw. Berechnung offen).</p>'
    else:
        if status == "achieved":
            progress_label = "erfüllt"
        elif exceeded:
            progress_label = "übertroffen"
        else:
            progress_label = f"{pct:.0f} %"
        scale_html = ""
        if _is_number(baseline) and _is_number(current) and _is_number(target):
            scale_html = f"""
      <div class="scale">
        <span>{fmt_number(baseline)} ({esc(baseline_year)})</span>
        <span class="current">{fmt_number(current)} ({esc(data_year)})</span>
        <span>{esc(operator)} {fmt_number(target)} ({esc(target_year)})</span>
      </div>"""
        progress_html = f"""
    <div class="progress">
      <div class="track" role="img" aria-label="Fortschritt {pct:.0f} Prozent">
        <div class="fill {esc(status)}" style="width: {pct:.1f}%"></div>
      </div>{scale_html}
      <p class="progress-label">{esc(progress_label)}</p>
    </div>
        """

    chart_html = render_history_chart(kr, sources)

    legal_url = kr.get("source_url")
    legal_label = source_key(sources, legal_url) or "Rechtsquelle"
    data_url = kr.get("source_url_data") or legal_url
    data_label = kr.get("source_key_data") or source_key(sources, data_url) or "Datenquelle"

    sources_html = f"""
    <p class="sources">
      <span>Ziel: <a href="{esc(legal_url)}">{esc(legal_label)}</a></span>
      <span>Daten: <a href="{esc(data_url)}">{esc(data_label)}</a></span>
    </p>
    """

    milestones = kr.get("milestones")
    milestones_html = ""
    if isinstance(milestones, list) and milestones:
        items = []
        for milestone in milestones:
            if not isinstance(milestone, dict):
                continue
            mark = dagger(milestone.get("derived"))
            items.append(
                f"<li>{esc(milestone.get('year'))}: {fmt_number(milestone.get('value'))}{mark} "
                f"— {esc(milestone.get('note'))}</li>"
            )
        if items:
            milestones_html = (
                "<p><strong>Meilensteine:</strong></p><ul>" + "".join(items) + "</ul>"
            )

    manual = ""
    if kr.get("manual_tracking"):
        manual = "<p><strong>Erfassung:</strong> manuell, jährlich.</p>"

    return f"""
    <article class="kr-card" id="{esc(anchor)}">
      <div class="kr-top">
        <div>
          <p class="kr-id">{esc(kid)}</p>
          <h3>{esc(kr.get('title'))}</h3>
        </div>
        {badge(status)}
      </div>
      <p class="kr-meta">{esc(kr.get('unit'))} · {esc(kr.get('basis'))}</p>
      {values_html}
      {progress_html}
      {chart_html}
      <p class="updated">Letztes Update: {esc(fmt_date(str(kr.get('updated', ''))))} · Datenjahr {esc(data_year)}</p>
      {sources_html}
      <details>
        <summary>Statusregel und Hinweise</summary>
        <p><strong>Statusregel:</strong> {esc(kr.get('status_rule'))}</p>
        <p><strong>Hinweise:</strong> {esc(kr.get('notes'))}</p>
        {manual}
        {milestones_html}
      </details>
    </article>
    """


def render_objective(
    objective: dict[str, Any],
    objective_krs: list[dict[str, Any]],
    sources: dict[str, Any],
) -> str:
    oid = str(objective["id"])
    aggregate = aggregate_status([kr["status"] for kr in objective_krs])
    counts = Counter(str(kr["status"]) for kr in objective_krs)
    counts_html = " ".join(
        f'<span class="count {esc(status)}">{counts[status]}× {esc(STATUS_LABELS[status])}</span>'
        for status in sorted(counts, key=lambda item: STATUS_ORDER.get(item, 99))
    )
    cards = "".join(render_card(kr, sources) for kr in objective_krs)
    return f"""
<section class="objective" id="{esc(oid.lower())}">
  <div class="obj-head">
    <div>
      <p class="obj-id">{esc(oid)}</p>
      <h2>{esc(objective.get('title'))}</h2>
    </div>
    {badge(aggregate)}
  </div>
  <p class="obj-counts">{counts_html}</p>
  <div class="cards">
    {cards}
  </div>
</section>
"""


def render(data: dict[str, Any]) -> str:
    meta = data["meta"]
    sources = meta["sources"]
    objectives: list[dict[str, Any]] = data["objectives"]
    krs: list[dict[str, Any]] = data["krs"]

    sections = []
    for objective in objectives:
        oid = objective["id"]
        objective_krs = [kr for kr in krs if kr["objective"] == oid]
        sections.append(render_objective(objective, objective_krs, sources))

    return f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>klima-okr — Dashboard</title>
<style>{CSS}</style>
</head>
<body>
<div class="page">
{render_header(data, sources)}
<main>
{''.join(sections)}
</main>
<footer class="page-foot">
  <p>Generiert aus <code>data/okr.yaml</code> — nicht von Hand editieren. Quelle: BAFU-THG-Inventar, Vintage {esc(fmt_date(str(meta.get('data_vintage', ''))))}. Offene Fragen OF-1 bis OF-6: siehe <code>docs/okr.md</code>.</p>
</footer>
</div>
<script src="/feedback.js" data-bob-page="Klima-OKR" defer></script>
</body>
</html>
"""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Dashboard aus data/okr.yaml erzeugen.")
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA, help="Pfad zur YAML-Quelle.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="Pfad zum HTML-Ziel.")
    args = parser.parse_args(argv)

    try:
        data = load_data(args.data)
        validate(data)
        page = render(data)
        args.output.write_text(page, encoding="utf-8")
    except ValidationError as exc:
        print(f"FEHLER: {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"FEHLER: Schreiben fehlgeschlagen: {exc}", file=sys.stderr)
        return 1

    print(f"OK: {args.output} aus {args.data} erzeugt ({len(data['krs'])} KRs).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
