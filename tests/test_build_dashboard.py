"""Tests für scripts/build_dashboard.py (Python unittest, keine Zusatzpakete)."""

from __future__ import annotations

import importlib.util
import io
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
