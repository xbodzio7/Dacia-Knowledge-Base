from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from offer_page import drive_label_pl  # noqa: E402


class OfferPagePowertrainLabelsTests(unittest.TestCase):
    def test_generic_powertrain_prefixes_are_polish(self) -> None:
        cases = {
            "electric 70": "napęd elektryczny 70",
            "hybrid 155": "pełna hybryda 155",
            "hybrid-G 150 4x4": "hybryda-G 150 4x4",
            "mild hybrid 140 4x2": "miękka hybryda 140 4x2",
            "mild hybrid-G 140 4x2": "miękka hybryda-G 140 4x2",
            "tribrid 150 4x4": "hybryda trójtrybowa 150 4x4",
        }
        for raw, expected in cases.items():
            with self.subTest(raw=raw):
                self.assertEqual(drive_label_pl(raw), expected)

    def test_dacia_engine_designations_are_preserved(self) -> None:
        for label in ("Eco-G 120", "TCe 110"):
            with self.subTest(label=label):
                self.assertEqual(drive_label_pl(label), label)


if __name__ == "__main__":
    unittest.main()
