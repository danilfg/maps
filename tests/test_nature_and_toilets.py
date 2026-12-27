import importlib.util
import tempfile
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET
import zipfile

spec=importlib.util.spec_from_file_location('export_nature_and_toilets',Path(__file__).resolve().parents[1]/'scripts/export_nature_and_toilets.py')
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)

class NatureAndToiletsTests(unittest.TestCase):
    def test_chains_do_not_bridge(self):
        a,b,c,d=(55.5,37.5),(55.6,37.6),(55.7,37.7),(55.8,37.8)
        out=mod.chains([(1,[a,b],{}),(2,[c,b],{}),(3,[d,(55.9,37.9)],{})])
        self.assertEqual(len(out),2)
        self.assertIn([a,b,c],[g for g,_,_ in out])
    def test_branch_not_joined(self):
        a,b,c,d=(55.5,37.5),(55.6,37.6),(55.7,37.7),(55.8,37.8)
        self.assertEqual(len(mod.chains([(1,[a,b],{}),(2,[b,c],{}),(3,[b,d],{})])),3)
    def test_classification(self):
        self.assertEqual(mod.classify({'highway':'steps'}),'stairs')
        self.assertEqual(mod.classify({'highway':'service'}),'road')
        self.assertIsNone(mod.classify({'highway':'construction'}))
        self.assertIsNone(mod.classify({'highway':'path','foot':'no'}))
    def test_toilet_exclusion_and_fee(self):
        def obj(i,x,**tags):
            return {'type':'node','id':i,'lat':55.6,'lon':x,'tags':{'amenity':'toilets',**tags}}
        data={'osm3s':{'timestamp_osm_base':'2026-12-27T00:00:00Z'},'elements':[obj(1,37.5,fee='no'),obj(2,37.6,access='customers'),obj(3,37.7),obj(4,37.5)]}
        with tempfile.TemporaryDirectory() as d:
            output=Path(d)/'test.kmz';stats=mod.toilets(data,'Test',output)
            self.assertEqual(stats['points'],2)
            self.assertEqual(stats['fees'],{'free':1,'unknown':1})
            self.assertEqual(stats['skipped'],{'access_or_inactive':1,'same_coordinate':1})
            with zipfile.ZipFile(output) as z:
                self.assertEqual(len(ET.fromstring(z.read('doc.kml')).findall('.//{'+mod.NS+'}Point')),2)
if __name__=='__main__':unittest.main()
