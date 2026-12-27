# Data license / Лицензия данных

The KMZ datasets in `cycling/`, `eco-trails/` and `toilets/` are derivative extracts of OpenStreetMap data, distributed under the Open Data Commons Open Database License (ODbL) v1.0.

**© OpenStreetMap contributors**

- Attribution and copyright: https://www.openstreetmap.org/copyright
- Full ODbL 1.0 text: https://opendatacommons.org/licenses/odbl/1-0/
- Attribution guidance: https://osmfoundation.org/wiki/Licence/Attribution_Guidelines

Redistribution, including modified databases, must comply with ODbL. The code license (MIT) does not apply to third-party map data. No claim is made to ownership of OpenStreetMap data.

## Source and processing

OSM data queried through Overpass API on 2026-12-26; source database timestamp 2026-12-26T09:54:18Z. Regions were selected using the Moscow (OSM relation 2555133) and Moscow Oblast (relation 51490) boundaries. Geometries reflect tagged OSM ways, not a survey of routes. Road-based lanes may be represented by the road centerline. Ways intersecting a region can extend beyond its boundary.

The original OSM way identifiers and source links are included in each imported track. The files are provided as-is, with no promise of completeness, accuracy or fitness for navigation.

| File | Bytes | SHA-256 |
|---|---:|---|
| cycling/Moscow_Cycling.kmz | 343608 | a03e5d4926a62069caf4ef425a33e85d1330ee3913f5d1ee602240478f806f6e |
| cycling/Moscow_Oblast_Cycling.kmz | 161055 | f7f7dd0eb1ac6523478673b5fc94c7348fd0b3108b595e04f8b58532ddaf3270 |
| toilets/Moscow_Public_Toilets.kmz | 47354 | ed8a1a656f0adaf2abb21992fc9913fc6e27eb945d4d8780fb15ccf163029f59 |
| eco-trails/Moscow_Eco_Trails.kmz | 8461 | e3329c08b1ea4693e58ee2ca799c5be8eac6b95a4fc54e479fda35b98a4f2de1 |
| toilets/Moscow_Oblast_Public_Toilets.kmz | 28793 | 969a293409b594a186b1ba17b3920e45f811dad933f4b345d30aa262fb509b65 |
| eco-trails/Moscow_Oblast_Eco_Trails.kmz | 11045 | b665f85fb2ffb989d8cf58d4d024e58a3dfb6214b51a57d91296c5a3402afd55 |

Nature trail and toilet extracts: OSM snapshot 2026-12-27T15:04:08Z, Overpass API (overpass.openstreetmap.fr). Route member tags checked against the OSM API on 2026-12-27. See [nature trail methods](eco-trails/README.md) and [toilet methods](toilets/README.md).

No third-party shelter data files are published here.
