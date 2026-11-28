"""Topology and provenance tests for the COD-AB governorate layer."""
import pathlib
import unittest
import io
import zipfile

import geopandas as gpd

ROOT = pathlib.Path(__file__).resolve().parents[1]
BOUNDARIES = ROOT / "data" / "external" / "hdx_cod_ab_syr"


class GovernorateBoundaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.adm0 = gpd.read_file(BOUNDARIES / "syr_admin0.geojson").to_crs("EPSG:6933")
        cls.adm1 = gpd.read_file(BOUNDARIES / "syr_admin1.geojson").to_crs("EPSG:6933")
        with zipfile.ZipFile(BOUNDARIES / "syr_admin_boundaries.geojson.zip") as archive:
            cls.adm2 = gpd.read_file(io.BytesIO(archive.read("syr_admin2.geojson"))).to_crs("EPSG:6933")
            cls.adm3 = gpd.read_file(io.BytesIO(archive.read("syr_admin3.geojson"))).to_crs("EPSG:6933")

    def test_expected_feature_counts(self):
        self.assertEqual(len(self.adm0), 1)
        self.assertEqual(len(self.adm1), 14)

    def test_governorate_pcodes_are_unique(self):
        self.assertEqual(self.adm1["adm1_pcode"].nunique(), 14)

    def test_geometries_are_valid_and_nonempty(self):
        self.assertTrue(self.adm0.geometry.is_valid.all())
        self.assertTrue(self.adm1.geometry.is_valid.all())
        self.assertFalse(self.adm0.geometry.is_empty.any())
        self.assertFalse(self.adm1.geometry.is_empty.any())

    def test_governorates_partition_country(self):
        country = self.adm0.geometry.union_all()
        governorates = self.adm1.geometry.union_all()
        self.assertLess(governorates.difference(country).area, 1.0)
        self.assertLess(country.difference(governorates).area, 1.0)

    def test_no_overlapping_governorate_area(self):
        union_area = self.adm1.geometry.union_all().area
        summed_area = self.adm1.geometry.area.sum()
        self.assertLess(abs(summed_area - union_area), 1.0)

    def test_adm2_and_adm3_partition_their_parent_levels(self):
        for child, parent in ((self.adm2, self.adm1), (self.adm3, self.adm2)):
            child_union = child.geometry.union_all()
            parent_union = parent.geometry.union_all()
            self.assertLess(child_union.difference(parent_union).area, 1.0)
            self.assertLess(parent_union.difference(child_union).area, 1.0)
            self.assertLess(abs(child.geometry.area.sum() - child_union.area), 1.0)


if __name__ == "__main__":
    unittest.main()
