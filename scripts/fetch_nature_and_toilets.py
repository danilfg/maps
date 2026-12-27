"""Fetch two OSM regional snapshots for export_nature_and_toilets.py."""
import argparse
import json
from pathlib import Path
import time
import urllib.parse
import urllib.request
from urllib.error import HTTPError, URLError
from export_nature_and_toilets import NATURE

REGIONS={'moscow':2555133,'oblast':51490}
PATTERN='экотроп|эко.?троп|экологическ.*троп|экологическ.*маршрут|экологическ.*дорож|эколого.*троп|nature.?trail|eco.?trail|экологическ.*путь|экомаршрут'
def get(url):
    for attempt in range(4):
        try:
            req=urllib.request.Request(url,headers={'User-Agent':'danilfg-maps-offline/1.0'})
            with urllib.request.urlopen(req,timeout=140) as r:data=json.load(r)
            if data.get('remark'):raise RuntimeError(data['remark'])
            return data
        except (HTTPError,URLError,TimeoutError,RuntimeError) as ex:
            if attempt==3:raise
            print(f'Retrying after {ex}',flush=True);time.sleep(10*(attempt+1))
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output-dir',type=Path,required=True)
    p.add_argument('--endpoint',default='https://overpass.openstreetmap.fr/api/interpreter')
    a=p.parse_args();a.output_dir.mkdir(parents=True,exist_ok=True)
    def write(file,data):
        (a.output_dir/file).write_text(json.dumps(data,ensure_ascii=False),encoding='utf-8')
    for region,rid in REGIONS.items():
        base=f'[out:json][timeout:120];rel({rid});map_to_area->.a;'
        queries={'toilets':base+'nwr["amenity"="toilets"](area.a);out center;',
                 'eco':base+f'''(rel["route"~"^(hiking|foot|walking|nature_trail)$"]["name"~"{PATTERN}",i](area.a);
  rel["route"="nature_trail"](area.a);
  way["highway"]["name"~"{PATTERN}",i](area.a);way["highway"]["description"~"{PATTERN}",i](area.a);
  nwr["name"~"{PATTERN}",i]["tourism"](area.a);
  nwr["tourism"="information"]["information"="nature_trail"](area.a);
  rel["route"~"^(hiking|foot|walking)$"]["name"~"тропа|trail",i](area.a);
  );out geom;'''}
        for kind,query in queries.items():
            data=get(a.endpoint+'?'+urllib.parse.urlencode({'data':query}))
            if not data.get('elements'):raise RuntimeError(f'No OSM elements for {region} {kind}')
            write(f'{region}_{kind}.json',data)
            print(region,kind,len(data['elements']),flush=True);time.sleep(10)
            if kind=='eco':
                for obj in data['elements']:
                    if obj['type']!='relation':continue
                    t=obj.get('tags',{})
                    if not (NATURE.search(t.get('name:ru') or t.get('name','')) or t.get('route')=='nature_trail' or t.get('educational')=='yes'):continue
                    i=obj['id'];write(f'eco_rel_{i}.json',get(f'https://api.openstreetmap.org/api/0.6/relation/{i}/full.json'));time.sleep(2)
if __name__=='__main__':main()
