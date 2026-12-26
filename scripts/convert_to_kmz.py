"""Convert a local, lawfully obtained GeoJSON FeatureCollection to KMZ.

Supports Point, LineString, MultiPoint and MultiLineString. Unsupported
geometry types are rejected rather than silently discarded.
"""
import argparse
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET
import zipfile

NS = "http://www.opengis.net/kml/2.2"
ET.register_namespace("", NS)

def add(parent, name, value=None):
    child = ET.SubElement(parent, f"{{{NS}}}{name}")
    child.text = value
    return child

def coordinate(parts):
    if not isinstance(parts, list) or len(parts) < 2:
        raise ValueError("Invalid GeoJSON coordinate")
    lon, lat = map(float, parts[:2])
    if not (math.isfinite(lon) and math.isfinite(lat) and -180 <= lon <= 180 and -90 <= lat <= 90):
        raise ValueError("Coordinate outside WGS84 bounds")
    return f"{lon:.8f},{lat:.8f}"

def geometry(placemark, kind, coords):
    if kind == "Point":
        add(add(placemark, "Point"), "coordinates", coordinate(coords))
    elif kind == "LineString":
        if len(coords) < 2:
            raise ValueError("Line must contain at least two coordinates")
        add(add(placemark, "LineString"), "coordinates", " ".join(map(coordinate, coords)))
    else:
        raise ValueError(f"Unsupported geometry: {kind}")

def convert(data, output, title, source, license_name):
    if data.get("type") != "FeatureCollection":
        raise ValueError("Expected a GeoJSON FeatureCollection")
    root = ET.Element(f"{{{NS}}}kml")
    doc = add(root, "Document")
    add(doc, "name", title)
    add(doc, "description", f"Source: {source}\nData license: {license_name}")
    count = 0
    for i, feature in enumerate(data.get("features", []), 1):
        g = feature.get("geometry") or {}
        kind, coords = g.get("type"), g.get("coordinates")
        props = feature.get("properties") or {}
        if kind in ("MultiPoint", "MultiLineString"):
            members, kind = coords, kind.removeprefix("Multi")
        else:
            members = [coords]
        for j, member in enumerate(members, 1):
            pm = add(doc, "Placemark")
            name = str(props.get("name") or f"Feature {i}")
            if len(members) > 1:
                name += f" ({j})"
            add(pm, "name", name)
            add(pm, "description", f"Source: {source}\nData license: {license_name}")
            geometry(pm, kind, member)
            count += 1
    if not count:
        raise ValueError("No supported features")
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("doc.kml", ET.tostring(root, encoding="utf-8", xml_declaration=True))
    return count

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--title", required=True)
    parser.add_argument("--source", required=True, help="Source attribution URL or name")
    parser.add_argument("--license", required=True, help="License applicable to input data")
    args = parser.parse_args()
    count = convert(json.loads(args.input.read_text(encoding="utf-8")), args.output, args.title, args.source, args.license)
    print(f"Exported {count} placemarks to {args.output}")

if __name__ == "__main__":
    main()
