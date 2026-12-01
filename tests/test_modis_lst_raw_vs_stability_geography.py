from pathlib import Path
import unittest
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
ASSET=ROOT/'web/assets/modis_lst_multivariate_patterns'
class TestModisLSTRawVsStabilityGeography(unittest.TestCase):
    def test_published_cell_assignments_are_complete_and_label_aligned(self):
        d=pd.read_csv(ASSET/'raw_vs_stability_cell_assignments.csv')
        self.assertEqual(len(d),6967)
        self.assertEqual(d.cell_id.nunique(),6967)
        self.assertEqual(set(d.raw_cluster.unique()),{1,2})
        self.assertEqual(set(d.stability_cluster.unique()),{1,2})
        self.assertTrue(d.raw_vs_stability_same_cell.isin([0,1]).all())
    def test_geographic_shares_sum_to_one_within_each_group(self):
        d=pd.read_csv(ASSET/'raw_vs_stability_geography.csv')
        for _,g in d.groupby(['model','geography','group']):
            self.assertAlmostEqual(g.within_group_share.sum(),1.0,places=10)
    def test_governorate_and_macroregion_outputs_cover_cells(self):
        gov=pd.read_csv(ASSET/'raw_vs_stability_governorate.csv')
        macro=pd.read_csv(ASSET/'raw_vs_stability_macroregion.csv')
        self.assertEqual(gov.governorate.nunique(),14)
        self.assertEqual(int(gov.cells.sum()),6967)
        self.assertEqual(int(macro.cells.sum()),6967)
        self.assertTrue(gov[['raw_cluster1_share','stability_cluster1_share','same_label_share']].apply(lambda x:x.between(0,1).all()).all())
    def test_conditional_agreement_covers_supported_strata(self):
        d=pd.read_csv(ASSET/'raw_vs_stability_conditional_agreement.csv')
        self.assertEqual(len(d),19)
        self.assertEqual(d.stratum_type.value_counts().to_dict(),{'adm1_name':12,'dominant_class':4,'macroregion':3})
        self.assertTrue(d.cells.ge(30).all())
        self.assertTrue(d.adjusted_rand_index.between(-1,1).all())
        self.assertNotIn('Damascus',set(d.loc[d.stratum_type.eq('adm1_name'),'stratum']))
        self.assertNotIn('Quneitra',set(d.loc[d.stratum_type.eq('adm1_name'),'stratum']))
    def test_crosswalk_and_profiles_present(self):
        cross=pd.read_csv(ASSET/'raw_vs_stability_crosswalk.csv')
        prof=pd.read_csv(ASSET/'raw_vs_stability_cluster_profiles.csv')
        self.assertEqual(int(cross.iloc[:,1:].to_numpy().sum()),6967)
        self.assertEqual(len(prof),4)
        self.assertTrue(prof.cells.gt(0).all())
        self.assertTrue((ROOT/'web/MODIS_LST_RAW_VS_STABILITY_GEOGRAPHY.md').exists())
        self.assertTrue((ROOT/'web/modis-lst-raw-vs-stability-clusters.png').exists())
        self.assertTrue((ROOT/'web/modis-lst-raw-vs-stability-governorates.png').exists())
if __name__=='__main__': unittest.main()
