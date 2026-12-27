"""Generate KMZ overlays from saved, region-specific OSM JSON snapshots.

Eco files: Overpass 'out geom' for explicitly named natural trails and educational
walking route relations, plus OSM /relation/{id}/full.json snapshots to classify
member ways. Toilet files: Overpass 'nwr["amenity"="toilets"];out center;'.
No interpolation or line bridging is performed. Output license: ODbL 1.0.
"""
import argparse
import collections as C
import json
import math
import re
import hashlib
from pathlib import Path
import xml.etree.ElementTree as ET
import zipfile

NS='http://www.opengis.net/kml/2.2'
ET.register_namespace('', NS)
ATTR='© OpenStreetMap contributors · ODbL 1.0 · https://www.openstreetmap.org/copyright · https://opendatacommons.org/licenses/odbl/1-0/'
EXCLUDED_ACCESS={'private','no','customers','permit','employees','staff','delivery','military'}
NATURE=re.compile(r'эко[\s-]*троп|экологическ.*(?:троп|маршрут|дорож|путь)|эколого.*троп|nature.?trail|eco.?trail|экомаршрут',re.I)
WALK={'footway','path','pedestrian','track','cycleway','steps','living_street','residential','service','unclassified','tertiary','secondary','primary'}
ROAD={'living_street','residential','service','unclassified','tertiary','secondary','primary'}
BAD={'construction','proposed','abandoned','disused','razed'}

def e(p,tag,v=None,**attrs):
    x=ET.SubElement(p,'{'+NS+'}'+tag,attrs)
    if v is not None:x.text=str(v)
    return x

def document(title,description):
    root=ET.Element('{'+NS+'}kml');doc=e(root,'Document')
    e(doc,'name',title);e(doc,'description',description+'\n'+ATTR)
    return root,doc

def save(root,path,points,lines):
    path.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('doc.kml',ET.tostring(root,encoding='utf-8',xml_declaration=True))
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        doc=ET.fromstring(z.read('doc.kml'))
        assert len(doc.findall('.//{'+NS+'}Point'))==points
        assert len(doc.findall('.//{'+NS+'}LineString'))==lines
    return {'path':str(path),'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}

def source(obj):
    return f'https://www.openstreetmap.org/{obj["type"]}/{obj["id"]}'

def coord(lat,lon):
    a,b=float(lat),float(lon)
    if not (54<=a<=57.5 and 34<=b<=42 and math.isfinite(a+b)):raise ValueError((lat,lon))
    return (a,b)

def loc(p):
    p=p.get('center',p);return coord(p['lat'],p['lon'])

def coords(obj):
    return [coord(x['lat'],x['lon']) for x in obj.get('geometry',[]) if x is not None] if all(x is not None for x in obj.get('geometry',[])) else []

def dist(a,b):
    rad=math.pi/180
    dlat=(b[0]-a[0])*rad;dlon=(b[1]-a[1])*rad
    q=math.sin(dlat/2)**2+math.cos(a[0]*rad)*math.cos(b[0]*rad)*math.sin(dlon/2)**2
    return 6371.0088*2*math.asin(min(1,math.sqrt(q)))

def toilets(data,name,path):
    time=data['osm3s']['timestamp_osm_base']
    root,doc=document(name+' — туалеты',f'Справочные точки amenity=toilets. OSM: {time}. Закрытый, частный, клиентский и пропускной доступ исключён при наличии тега; отсутствие access не означает подтверждённую общедоступность. Точки зданий и полигонов показаны по центру OSM, не обязательно по входу. Не проверено на местности.')
    group=C.Counter(); wheel=C.Counter(); skipped=C.Counter(); seen=set()
    candidates=sorted(data['elements'],key=lambda x:(-sum(k in x.get('tags',{}) for k in ('fee','wheelchair','opening_hours','access')),x['type']!='node',x['id']))
    for obj in candidates:
        t=obj.get('tags',{})
        if t.get('amenity')!='toilets' or any(t.get(k) in EXCLUDED_ACCESS for k in ('access','toilets:access','foot')) or any(t.get(k)=='yes' for k in ('disused','abandoned','construction')):skipped['access_or_inactive']+=1;continue
        try:a,b=loc(obj)
        except (KeyError,ValueError,TypeError):skipped['missing_location']+=1;continue
        key=(round(a,6),round(b,6))
        if key in seen:skipped['same_coordinate']+=1;continue
        seen.add(key)
        fee=t.get('fee'); fee_cat='free' if fee=='no' else 'paid' if fee and fee!='unknown' else 'unknown'
        price={'free':'бесплатно','paid':'платный','unknown':'оплата не указана'}[fee_cat]
        w=t.get('wheelchair','unknown')
        access={'yes':'общедоступный по OSM','permissive':'разрешён владельцем по OSM'}.get(t.get('access'),'доступ не подтверждён')
        title=f'🚻 {t.get("name:ru") or t.get("name") or "Туалет"} · {price}'
        if w in ('yes','designated'):title+=' · ♿'
        p=e(doc,'Placemark');e(p,'name',title)
        details=[f'Оплата: {price}'+(f' ({fee})' if fee and fee not in ('yes','no','unknown') else ''),f'Доступ: {access}',f'Для пользователей кресел-колясок: '+{'yes':'да','designated':'предназначен','no':'нет','limited':'ограниченно'}.get(w,'не указано'),f'Часы работы: {t.get("opening_hours","не указаны")}']
        for k,lab in [('toilets:wheelchair','Кабина для колясок'),('changing_table','Пеленальный столик'),('charge','Тариф'),('description','Описание'),('operator','Оператор'),('check_date','Дата проверки в OSM')]:
            if k in t:details.append(lab+': '+t[k])
        if obj['type']!='node':details.append('Координаты центра объекта, не точка входа.')
        details.extend([source(obj),'Не проверено на местности. '+ATTR])
        e(p,'description','\n'.join(details))
        style=e(p,'Style');icon=e(style,'IconStyle');e(icon,'color',{'free':'ff3fa339','paid':'ff008bff','unknown':'ff888888'}[fee_cat]);e(icon,'scale','1')
        point=e(p,'Point');e(point,'coordinates',f'{b:.7f},{a:.7f}')
        group[fee_cat]+=1;wheel[w]+=1
    assert seen
    return save(root,path,len(seen),0)|{'points':len(seen),'fees':dict(group),'wheelchair':dict(wheel),'skipped':dict(skipped),'snapshot':time}

def classify(tags):
    h=tags.get('highway')
    if h not in WALK or tags.get('access') in ('private','no','military','employees','staff') or tags.get('foot') in ('no','private'):return None
    return 'stairs' if h=='steps' else 'road' if h in ROAD else 'path'

def chains(items):
    """Join only exact connected endpoints and stop at branch nodes."""
    if not items:return []
    adj=C.defaultdict(list)
    for i,(_,g,_) in enumerate(items):
        adj[g[0]].append(i);adj[g[-1]].append(i)
    used=set();out=[]
    def walk(i,start):
        g=[]; ids=[]; tags=[]
        while i not in used:
            used.add(i);wid,pts,t=items[i]
            if pts[0]!=start:pts=pts[::-1]
            if g:assert g[-1]==pts[0]
            g+=pts[1:] if g else pts
            ids.append(wid);tags.append(t);start=pts[-1]
            if len(adj[start])!=2:break
            remain=[j for j in adj[start] if j not in used]
            if len(remain)!=1:break
            i=remain[0]
        return g,ids,tags
    for start,idxs in adj.items():
        if len(idxs)!=2:
            for i in idxs:
                if i not in used:out.append(walk(i,start))
    for i,(_,g,_) in enumerate(items):
        if i not in used:out.append(walk(i,g[0]))
    assert len(used)==len(items)
    return out

def eco(data,name,path,reldir):
    time=data['osm3s']['timestamp_osm_base']
    root,doc=document(name+' — экотропы',f'Из OpenStreetMap: {time}. Линии показывают только размеченные участки и явно названные природные/познавательные маршруты. Цвет: зелёный — дорожка, оранжевый — лестница, синий — участок дороги. Разрывы не соединены. Не проверено на местности; это пешие маршруты, не гарантия доступности коляской или велосипедом; посещение ООПТ может требовать билета/экскурсии.')
    counts=C.Counter(); lengths=C.Counter(); skipped=C.Counter(); rels=[]; used=set(); markers=0
    def line(title,kind,g,ids,tags,src,notes='',part=False):
        if len(g)<2 or len(set(g))<2:return
        km=sum(dist(a,b) for a,b in zip(g,g[1:]));counts[kind]+=1;lengths[kind]+=km
        label={'path':'дорожка','stairs':'лестница','road':'участок дороги'}[kind]
        p=e(doc,'Placemark');e(p,'name',f'{title} · {label} · {km:.2f} км')
        details=[f'{label}; длина этой линии {km:.2f} км.',src,'OSM way IDs: '+', '.join(map(str,ids)),notes]
        for k,lab in [('surface','Покрытие'),('incline','Уклон'),('wheelchair','Доступность'),('bicycle','Велосипеды'),('fee','Плата'),('access','Доступ')]:
            v=sorted(set(t[k] for t in tags if k in t))
            if v:details.append(f'{lab}: '+', '.join(v))
        details.append('Непроверенный фрагмент карты; лестницы и ограничения могут отсутствовать в OSM. '+ATTR)
        e(p,'description','\n'.join(d for d in details if d));st=e(p,'Style');ls=e(st,'LineStyle');e(ls,'color',{'path':'ff2da344','stairs':'ff008bff','road':'ffee7718'}[kind]);e(ls,'width','5')
        l=e(p,'LineString');e(l,'tessellate',1);e(l,'coordinates',' '.join(f'{b:.7f},{a:.7f}' for a,b in g))
    for obj in data['elements']:
        if obj['type']!='relation':continue
        t=obj.get('tags',{}); title=t.get('name:ru') or t.get('name','')
        if not (NATURE.search(title) or t.get('route')=='nature_trail' or t.get('educational')=='yes'):continue
        fullfile=reldir/f'eco_rel_{obj["id"]}.json'
        if not fullfile.exists():raise ValueError('Missing member tags '+str(fullfile))
        tags={w['id']:w.get('tags',{}) for w in json.loads(fullfile.read_text())['elements'] if w['type']=='way'}
        pools=C.defaultdict(list); excluded=0; referenced=set()
        for m in obj.get('members',[]):
            if m['type']!='way' or m['ref'] in referenced:continue
            referenced.add(m['ref']);wt=tags.get(m['ref'],{});kind=classify(wt);g=coords(m)
            if not kind or len(g)<2:excluded+=1;continue
            pools[kind].append((m['ref'],g,wt));used.add(m['ref'])
        note='Природный маршрут по связи OSM; отдельные части могут быть разорваны.'
        if excluded:note+=f' Исключено неподходящих/незавершённых участков: {excluded}.'
        if t.get('fee')=='yes' or any(w.get('access')=='customers' for w in tags.values()):note+=' Платное посещение/доступ посетителей; уточнить условия.'
        if pools:rels.append({'name':title,'id':obj['id'],'excluded':excluded})
        for kind,items in pools.items():
            for g,ids,ts in chains(items):line(title,kind,g,ids,ts,source(obj),note,True)
    pools=C.defaultdict(list)
    for obj in data['elements']:
        t=obj.get('tags',{}); title=t.get('name:ru') or t.get('name') or 'Экотропа'
        if obj['type']=='node' and t.get('tourism')=='information' and NATURE.search(title):
            a,b=loc(obj);p=e(doc,'Placemark');e(p,'name',title+' · информационный стенд');e(p,'description','Точка информационного стенда, не начало маршрута. '+source(obj)+'\n'+ATTR);po=e(p,'Point');e(po,'coordinates',f'{b:.7f},{a:.7f}');markers+=1
        if obj['type']!='way' or obj['id'] in used or not NATURE.search(title+' '+t.get('description','')):continue
        kind=classify(t);g=coords(obj)
        if not kind or len(g)<2:skipped['excluded_or_invalid']+=1;continue
        if 'ПущиЭкотропа' in title or 'ПущиноЭкотропа' in title:title='Экотропа Пущино'
        pools[(title,kind)].append((obj['id'],g,t))
    for (title,kind),items in pools.items():
        for g,ids,ts in chains(items):
            line(title,kind,g,ids,ts,'\n'.join(f'https://www.openstreetmap.org/way/{i}' for i in ids),'Именованный фрагмент, не обязательно полный маршрут.')
    assert counts
    return save(root,path,markers,sum(counts.values()))|{'lines':sum(counts.values()),'types':dict(counts),'length_km':{k:round(v,2) for k,v in lengths.items()},'markers':markers,'relations':rels,'skipped':dict(skipped),'snapshot':time}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input-dir',type=Path,required=True)
    parser.add_argument('--output-dir',type=Path,required=True)
    parser.add_argument('--stats',type=Path,required=True)
    args=parser.parse_args();stats={}
    for reg,label,stem in [('moscow','Москва','Moscow'),('oblast','Московская область','Moscow_Oblast')]:
        for cat,fn,func in [('toilets','Public_Toilets',toilets),('eco','Eco_Trails',eco)]:
            data=json.loads((args.input_dir/f'{reg}_{cat}.json').read_text())
            target=args.output_dir/('toilets' if cat=='toilets' else 'eco-trails')/f'{stem}_{fn}.kmz'
            stats[reg+'_'+cat]=func(data,label,target,*([args.input_dir] if cat=='eco' else []))
    args.stats.write_text(json.dumps(stats,ensure_ascii=False,indent=2))
    print(json.dumps(stats,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
