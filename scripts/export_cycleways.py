from pathlib import Path
import argparse, json, xml.etree.ElementTree as ET, zipfile, math, collections, urllib.request, urllib.parse
NS='http://www.opengis.net/kml/2.2'
ET.register_namespace('', NS)
def el(parent,tag,value=None,**attrs):
    child=ET.SubElement(parent,'{'+NS+'}'+tag,attrs)
    if value is not None: child.text=str(value)
    return child
def dist(a,b):
    rad=math.pi/180
    dlat=(b[0]-a[0])*rad; dlon=(b[1]-a[1])*rad
    x=math.sin(dlat/2)**2+math.cos(a[0]*rad)*math.cos(b[0]*rad)*math.sin(dlon/2)**2
    return 6371.0088*2*math.asin(min(1,math.sqrt(x)))
categories={
 'dedicated':('Выделенные велодорожки','ff38a329'),
 'lanes':('Велополосы','ffee7718'),
 'shared':('Совмещённые дорожки и полосы','ff008bff')
}
def classify(t):
    if t.get('highway') in ('proposed','construction','abandoned','disused','razed') or t.get('bicycle') in ('no','dismount'): return None
    h=t.get('highway')
    if h=='cycleway':
        if t.get('segregated')=='no' or (t.get('foot') in ('yes','designated') and t.get('segregated')!='yes'): return 'shared'
        return 'dedicated'
    if h in ('path','footway','pedestrian','track') and t.get('bicycle')=='designated':
        if t.get('segregated')=='yes' or t.get('foot')=='no': return 'dedicated'
        return 'shared'
    v={t.get(k) for k in ('cycleway','cycleway:left','cycleway:right','cycleway:both')}
    if v & {'track','opposite_track'}: return 'dedicated'
    if v & {'lane','opposite_lane'}: return 'lanes'
    if v & {'shared_lane','share_busway','opposite_share_busway'}: return 'shared'
    return None

def build(source, title, output):
    data=source; counts=collections.Counter(); lengths=collections.Counter()
    timestamp=data['osm3s']['timestamp_osm_base']
    if data.get('remark'): raise RuntimeError(data['remark'])
    root=ET.Element('{'+NS+'}kml'); doc=el(root,'Document')
    el(doc,'name',title)
    el(doc,'description',f'Велоинфраструктура из OpenStreetMap по состоянию на {timestamp}. © OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright. Зеленый — выделенная, синий — велополосы, оранжевый — совмещенная. Геометрия отражает разметку OSM; велополосы могут быть показаны по оси дороги. Не все объекты доступны для проезда.')
    # Use inline LineStyle as well as color settings so track parsers can recognize the color.
    ids=set(); nbad=0
    for cat,(label,color) in categories.items():
        for w in data['elements']:
            t=w.get('tags',{}); wid=w['id']
            if w.get('type')!='way' or classify(t)!=cat or wid in ids: continue
            geom=w.get('geometry',[])
            if len(geom)<2 or any(x is None or 'lat' not in x or 'lon' not in x for x in geom):
                nbad+=1; continue
            points=[(x['lat'],x['lon']) for x in geom]
            if any(not(53<=a<=58 and 33<=b<=43) for a,b in points): raise ValueError(f'Unexpected coordinate in {wid}')
            if len(set(points))<2: nbad+=1; continue
            ids.add(wid)
            counts[cat]+=1; lengths[cat]+=sum(dist(a,b) for a,b in zip(points,points[1:]))
            pm=el(doc,'Placemark')
            name=t.get('name:ru') or t.get('name') or t.get('ref')
            el(pm,'name',f'{name} — {label.lower()}' if name else f'{label} · OSM {wid}')
            admin_access=t.get('access')
            details=[f'{label}. OSM way {wid}',f'https://www.openstreetmap.org/way/{wid}',f'© OpenStreetMap contributors — ODbL 1.0 — https://www.openstreetmap.org/copyright']
            if admin_access: details.append('access='+admin_access)
            for k in ('bicycle','foot','surface','segregated','cycleway','cycleway:left','cycleway:right','cycleway:both'):
                if k in t: details.append(f'{k}={t[k]}')
            el(pm,'description','\n'.join(details))
            style=el(pm,'Style'); linestyle=el(style,'LineStyle'); el(linestyle,'color',color); el(linestyle,'width',4)
            line=el(pm,'LineString'); el(line,'tessellate',1)
            el(line,'coordinates',' '.join(f'{b:.7f},{a:.7f}' for a,b in points))
    if not ids: raise RuntimeError('No valid ways')
    Path(output).parent.mkdir(parents=True,exist_ok=True)
    xml=ET.tostring(root, encoding='utf-8',xml_declaration=True)
    with zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z: z.writestr('doc.kml',xml)
    with zipfile.ZipFile(output) as z:
        assert z.testzip() is None
        parsed=ET.fromstring(z.read('doc.kml'))
        assert len(parsed.findall('.//{'+NS+'}LineString'))==len(ids)
        assert len(parsed.findall('.//{'+NS+'}Placemark'))==len(ids)
    print(json.dumps({'title':title,'source_time':timestamp,'input_ways':len(data['elements']),'counts':counts,'lengths':{k:round(v,1) for k,v in lengths.items()},'discard_invalid':nbad,'bytes':Path(output).stat().st_size},ensure_ascii=False),flush=True)


REGIONS = {"moscow": (2555133, "Москва — велодорожки"), "oblast": (51490, "Московская область — велодорожки")}
DEFAULT_ENDPOINTS = ["https://overpass.kumi.systems/api/interpreter", "https://overpass-api.de/api/interpreter"]
def make_query(relation_id):
    return f'[out:json][timeout:120];rel({relation_id});map_to_area->.a;' + r"""(
way["highway"="cycleway"](area.a);
way["highway"~"^(path|footway|pedestrian|track)$"]["bicycle"="designated"](area.a);
way["highway"]["cycleway"~"^(lane|track|opposite_lane|opposite_track|shared_lane|share_busway|opposite_share_busway)$"](area.a);
way["highway"]["cycleway:left"~"^(lane|track|opposite_lane|opposite_track|shared_lane|share_busway|opposite_share_busway)$"](area.a);
way["highway"]["cycleway:right"~"^(lane|track|opposite_lane|opposite_track|shared_lane|share_busway|opposite_share_busway)$"](area.a);
way["highway"]["cycleway:both"~"^(lane|track|opposite_lane|opposite_track|shared_lane|share_busway|opposite_share_busway)$"](area.a);
);out geom;"""

def fetch(region, endpoint=None):
    relation_id, _ = REGIONS[region]
    query = make_query(relation_id)
    for url in ([endpoint] if endpoint else DEFAULT_ENDPOINTS):
        try:
            request = urllib.request.Request(url + "?" + urllib.parse.urlencode({"data": query}), headers={"User-Agent": "danilfg-maps/1.0"})
            with urllib.request.urlopen(request, timeout=160) as response:
                data = json.load(response)
            if data.get("remark"):
                raise RuntimeError(data["remark"])
            return data
        except (OSError, ValueError, RuntimeError) as error:
            print(f"Overpass request failed: {error}")
    raise RuntimeError("Unable to download complete data. Retry later or use --input.")

def main():
    parser = argparse.ArgumentParser(description="Export publicly mapped cycling infrastructure to KML/KMZ.")
    parser.add_argument("--region", choices=REGIONS, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--input", type=Path, help="Local Overpass JSON from the same region; bypasses network")
    parser.add_argument("--endpoint", help="Alternate Overpass interpreter URL")
    args = parser.parse_args()
    data = json.loads(args.input.read_text(encoding="utf-8")) if args.input else fetch(args.region, args.endpoint)
    build(data, REGIONS[args.region][1], args.output)

if __name__ == "__main__":
    main()
