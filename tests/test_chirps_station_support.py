"""Regression tests for CHIRPS v3 station diagnostic parsing and distance calculations."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import numpy as np

from src.analyze_chirps_v3_station_support import haversine_distances, read_station_list


class ChirpsStationSupportTests(unittest.TestCase):
    def test_unquoted_commas_in_station_names_are_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "stations.csv"
            path.write_text(
                "latitude,longitude,country_seqnum,country_name,station_name\n"
                "35.4,35.933,231,Syria,BASEL ASSAD INT. A\n"
                "34.0,36.0,231,Syria,STATION, NORTH\n",
                encoding="utf-8",
            )
            frame, repaired = read_station_list(path)
        self.assertEqual(repaired, 1)
        self.assertEqual(frame.iloc[1]["station_name"], "STATION, NORTH")
        self.assertEqual(frame.iloc[1]["country_name"], "Syria")

    def test_short_rows_are_padded_without_shifting_columns(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "stations.csv"
            path.write_text(
                "latitude,longitude,country_seqnum,country_name,station_name\n"
                "35.4,35.933,231,Syria\n",
                encoding="utf-8",
            )
            frame, repaired = read_station_list(path)
        self.assertEqual(repaired, 0)
        self.assertEqual(frame.iloc[0]["country_name"], "Syria")
        self.assertEqual(frame.iloc[0]["station_name"], "")

    def test_haversine_uses_kilometres(self):
        distances = haversine_distances(
            0.0, 0.0, np.array([1.0]), np.array([0.0])
        )
        self.assertAlmostEqual(float(distances[0]), 111.195, places=2)


if __name__ == "__main__":
    unittest.main()
