import importlib.util
import pathlib
import tempfile
import unittest
import zipfile
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location("export_cycleways", pathlib.Path(__file__).parents[1] / "scripts" / "export_cycleways.py")
exporter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(exporter)

class ExportTests(unittest.TestCase):
    def test_classification(self):
        self.assertEqual(exporter.classify({"highway":"cycleway"}), "dedicated")
        self.assertEqual(exporter.classify({"highway":"residential","cycleway:right":"lane"}), "lanes")
        self.assertEqual(exporter.classify({"highway":"path","bicycle":"designated","segregated":"no"}), "shared")
        self.assertIsNone(exporter.classify({"highway":"cycleway","bicycle":"no"}))
    def test_export(self):
        data = {"osm3s":{"timestamp_osm_base":"2026-01-01T00:00:00Z"},"elements":[
            {"type":"way","id":123,"tags":{"highway":"cycleway"}, "geometry":[{"lat":55.7,"lon":37.6},{"lat":55.71,"lon":37.61}]},
            {"type":"way","id":124,"tags":{"highway":"cycleway","bicycle":"no"},"geometry":[{"lat":55.7,"lon":37.6},{"lat":55.71,"lon":37.61}]}
        ]}
        with tempfile.TemporaryDirectory() as td:
            out=pathlib.Path(td)/"test.kmz"
            exporter.build(data,"Test",out)
            with zipfile.ZipFile(out) as z:
                self.assertIsNone(z.testzip())
                doc=ET.fromstring(z.read("doc.kml"))
                self.assertEqual(len(doc.findall(".//{http://www.opengis.net/kml/2.2}LineString")),1)
                self.assertIn("OpenStreetMap",z.read("doc.kml").decode())
    def test_query(self):
        self.assertIn('rel(2555133)',exporter.make_query(2555133))
        self.assertIn('out geom;',exporter.make_query(2555133))
if __name__ == "__main__":
    unittest.main()
