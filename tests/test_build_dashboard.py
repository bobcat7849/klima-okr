"""Tests für scripts/build_dashboard.py (Python unittest, keine Zusatzpakete)."""

from __future__ import annotations

import importlib.util
import io
import re
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "okr.yaml"

_spec = importlib.util.spec_from_file_location(
    "build_dashboard", ROOT / "scripts" / "build_dashboard.py"
)
assert _spec is not None and _spec.loader is not None
bd = importlib.util.module_from_spec(_spec)
sys.modules["build_dashboard"] = bd
_spec.loader.exec_module(bd)


def load_data() -> dict[str, Any]:
    return bd.load_data(DATA)


CHART_IDS = {
    "kr-1-1",
    "kr-1-2",
    "kr-2-1",
    "kr-2-2",
    "kr-2-3",
    "kr-2-4",
    "kr-2-5",
    "kr-3-1",
    "kr-3-2",
    "kr-4-2",
    "kr-4-3",
    "kr-5-1",
    "kr-5-2",
}
NO_CHART_IDS = {"kr-1-3", "kr-1-4", "kr-3-3", "kr-4-1"}


def cards(page: str) -> dict[str, str]:
    return {
        match.group(1): match.group(2)
        for match in re.finditer(
            r'<article class="kr-card" id="([^"]+)">(.*?)</article>', page, re.DOTALL
        )
    }


class BuildDashboardTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)
        self.out = self.tmp / "dashboard.html"

    def write_data(self, data: dict[str, Any]) -> Path:
        path = self.tmp / "okr.yaml"
        path.write_text(
            yaml.safe_dump(data, allow_unicode=True, sort_keys=False),
            encoding="utf-8",
        )
        return path

    def run_main(self, data_path: Path) -> tuple[int, str]:
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code = bd.main(["--data", str(data_path), "--output", str(self.out)])
        return code, stderr.getvalue()

    def test_full_valid_run_contains_all_kr_ids(self) -> None:
        data_path = self.tmp / "okr.yaml"
        shutil.copyfile(DATA, data_path)

        code, stderr = self.run_main(data_path)

        self.assertEqual(code, 0, stderr)
        page = self.out.read_text(encoding="utf-8")
        krs = load_data()["krs"]
        self.assertEqual(len(krs), 17)
        for kr in krs:
            self.assertIn(str(kr["id"]), page)

    def test_generated_dashboard_carries_feedback_script_once(self) -> None:
        """TD-002(a): die Injektionszeile überlebt jede Neugenerierung.

        Fehlt die Zeile, hat die generierte Seite keinen Feedback-Einstieg
        (FR-001); doppelt eingefügt entstehen zwei Buttons (DOM-Kollision).
        """

        data_path = self.tmp / "okr.yaml"
        shutil.copyfile(DATA, data_path)

        code, stderr = self.run_main(data_path)

        self.assertEqual(code, 0, stderr)
        page = self.out.read_text(encoding="utf-8")
        line = '<script src="/feedback.js" data-bob-page="Klima-OKR" defer></script>'
        self.assertEqual(page.count(line), 1)
        self.assertEqual(page.count("feedback.js"), 1)
        self.assertRegex(page, re.escape(line) + r"\s*</body>")

    def test_compact_objective_tables_are_gone(self) -> None:
        data_path = self.tmp / "okr.yaml"
        shutil.copyfile(DATA, data_path)

        code, stderr = self.run_main(data_path)

        self.assertEqual(code, 0, stderr)
        page = self.out.read_text(encoding="utf-8")
        self.assertNotIn("<table", page)
        self.assertNotIn("Δ (Ist−Ziel)", page)
        self.assertNotIn(">Übersicht<", page)
        self.assertNotIn('class="table-title"', page)

    def test_history_charts_render_for_exact_kr_set(self) -> None:
        data_path = self.tmp / "okr.yaml"
        shutil.copyfile(DATA, data_path)

        code, stderr = self.run_main(data_path)

        self.assertEqual(code, 0, stderr)
        page = self.out.read_text(encoding="utf-8")
        page_cards = cards(page)
        chart_ids = {
            kr_id for kr_id, block in page_cards.items() if 'class="chart"' in block
        }
        self.assertEqual(chart_ids, CHART_IDS)
        for kr_id in CHART_IDS:
            block = page_cards[kr_id]
            self.assertIn('class="ideal"', block, kr_id)
            self.assertIn('stroke-dasharray="5 4"', block, kr_id)
            self.assertIn('<polyline class="real"', block, kr_id)
            self.assertIn('class="target-label"', block, kr_id)
            self.assertIn('class="chart-current"', block, kr_id)
            self.assertIn("idealer Pfad", block, kr_id)
            self.assertIn("realer Verlauf", block, kr_id)
        for kr_id in NO_CHART_IDS:
            self.assertNotIn('class="chart"', page_cards[kr_id], kr_id)

    def test_chart_padding_does_not_extend_below_zero_without_negative_data(
        self,
    ) -> None:
        data = load_data()
        kr = next(kr for kr in data["krs"] if kr["id"] == "KR-4.2")
        chart = bd.render_history_chart(kr, data["meta"]["sources"])

        self.assertIn('<polyline class="real"', chart)
        bottom = bd.CHART_HEIGHT - bd.CHART_BOTTOM
        y_coords = [
            float(value)
            for value in re.findall(r'(?:cy|y1|y2)="(-?[0-9.]+)"', chart)
        ]
        for points_attr in re.findall(r'points="([^"]+)"', chart):
            y_coords.extend(
                float(pair.split(",")[1]) for pair in points_attr.split()
            )
        self.assertTrue(y_coords)
        self.assertLessEqual(max(y_coords), bottom + 1e-9)

    def test_history_with_fewer_than_two_points_renders_no_chart(self) -> None:
        data = load_data()
        kr = next(kr for kr in data["krs"] if kr["id"] == "KR-2.2")
        kr["history"] = kr["history"][:1]
        data_path = self.write_data(data)

        code, stderr = self.run_main(data_path)

        self.assertEqual(code, 0, stderr)
        page = self.out.read_text(encoding="utf-8")
        self.assertNotIn('class="chart"', cards(page)["kr-2-2"])

    def test_history_validation_rejects_non_ascending_year(self) -> None:
        data = load_data()
        kr = next(kr for kr in data["krs"] if kr["id"] == "KR-2.2")
        kr["history"][1]["year"] = kr["history"][0]["year"]
        data_path = self.write_data(data)

        code, stderr = self.run_main(data_path)

        self.assertEqual(code, 1)
        self.assertIn("KR-2.2", stderr)
        self.assertIn("streng aufsteigend", stderr)
        self.assertNotIn("Traceback", stderr)

    def test_history_validation_rejects_non_int_year(self) -> None:
        data = load_data()
        kr = next(kr for kr in data["krs"] if kr["id"] == "KR-2.2")
        kr["history"][0]["year"] = "1990"
        data_path = self.write_data(data)

        code, stderr = self.run_main(data_path)

        self.assertEqual(code, 1)
        self.assertIn("KR-2.2", stderr)
        self.assertIn("muss eine Ganzzahl sein", stderr)
        self.assertNotIn("Traceback", stderr)

    def test_invalid_status_aborts_cleanly(self) -> None:
        data = load_data()
        data["krs"][0]["status"] = "bogus"
        data_path = self.write_data(data)

        code, stderr = self.run_main(data_path)

        self.assertEqual(code, 1)
        self.assertIn("FEHLER", stderr)
        self.assertIn("unerlaubter Status", stderr)
        self.assertNotIn("Traceback", stderr)

    def test_rule_a_cross_check_catches_tampered_status(self) -> None:
        data = load_data()
        kr25 = next(kr for kr in data["krs"] if kr["id"] == "KR-2.5")
        self.assertEqual(kr25["status"], "off_track")
        kr25["status"] = "at_risk"
        data_path = self.write_data(data)

        code, stderr = self.run_main(data_path)

        self.assertEqual(code, 1)
        self.assertIn("KR-2.5", stderr)
        self.assertIn("berechnet 'off_track'", stderr)

    def test_rule_a_status_matches_declared_status(self) -> None:
        data = load_data()
        checked = 0
        for kr in data["krs"]:
            if not str(kr["status_rule"]).startswith("Regel A"):
                continue
            baseline = kr["baseline_value"]
            target = kr["target_value"]
            current = kr["current_value"]
            if baseline is None or target is None or current is None:
                continue
            baseline_year = kr["baseline_year"]
            target_year = kr["target_year"]
            data_year = kr["data_year"]
            fraction = (data_year - baseline_year) / (target_year - baseline_year)
            path = baseline + (target - baseline) * fraction
            if current <= path:
                expected = "on_track"
            elif current <= path * 1.05:
                expected = "at_risk"
            else:
                expected = "off_track"
            self.assertEqual(expected, kr["status"], kr["id"])
            checked += 1
        self.assertGreaterEqual(checked, 10)
        bd.validate(data)


if __name__ == "__main__":
    unittest.main()
