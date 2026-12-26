import importlib.util
import pathlib
import tempfile
import unittest
import zipfile
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location("convert_to_kmz", pathlib.Path(__file__).parents[1] / "scripts" / "convert_to_kmz.py")
converter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(converter)

class ConversionTests(unittest.TestCase):
    def test_points_and_lines(self):
        data={"type":"FeatureCollection","features":[
            {"type":"Feature","properties":{"name":"Point"},"geometry":{"type":"Point","coordinates":[37.6,55.7]}},
            {"type":"Feature","properties":{"name":"Line"},"geometry":{"type":"LineString","coordinates":[[37.6,55.7],[37.61,55.71]]}}
        ]}
        with tempfile.TemporaryDirectory() as td:
            out=pathlib.Path(td)/"test.kmz"
            self.assertEqual(converter.convert(data,out,"Test","Example","CC0"),2)
            with zipfile.ZipFile(out) as z:
                self.assertIsNone(z.testzip())
                doc=ET.fromstring(z.read("doc.kml"))
                self.assertEqual(len(doc.findall(".//{http://www.opengis.net/kml/2.2}Placemark")),2)
    def test_invalid_coordinate(self):
        with self.assertRaises(ValueError):
            converter.coordinate([1000,55.7])

if __name__ == "__main__":
    unittest.main()
