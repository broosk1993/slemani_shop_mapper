#!/usr/bin/env python3
"""Every shop and other place in or within 30 m of a section's buildings, as OSM has it: type, level, distance, address.   python3 address_check.py s588
Rule (Rawaz, 31 Dec 2026): every place in the section carries an address. Look at the lines with "miss". A place behind the section isn't ours."""
import json,math,re,sys
ID=sys.argv[1]
from shapely.geometry import Polygon,Point,LineString
X=json.load(open(f'data/around_{ID}.json'));N={e['id']:e for e in X if e['type']=='node'};W={e['id']:e for e in X if e['type']=='way'}
k=lambda a,b:(b*90400,a*111195);t=lambda e:e.get('tags') or {}
g=json.load(open(f'data/{ID}/road.geojson'));g=g['features'][0] if 'features' in g else g;g=g.get('geometry',g)['coordinates'];road=LineString([k(p[1],p[0]) for p in g])
F=json.load(open(f'shop_mapper/sections/{ID}.geojson'))['features'];ours=[Polygon([k(b,a) for a,b in f['geometry']['coordinates'][0]]) for f in F]
MAIN=['shop','amenity','office','tourism','leisure','healthcare','craft']
def geo(e):
    if e['type']=='node': return Point(k(e['lat'],e['lon']))
    return Polygon([k(N[n]['lat'],N[n]['lon']) for n in e['nodes']])
P=[]
for e in X:
    T=t(e)
    if not any(x in T for x in MAIN) or e['type']=='relation' or T.get('amenity') in('bench','waste_basket','parking','taxi','parking_entrance'): continue
    if e['type']=='way' and len(e['nodes'])<4: continue
    G=geo(e);dm=min(G.distance(b) for b in ours)
    if dm<30: P.append((G.centroid.x,e,round(dm),round(G.distance(road))))
P.sort(key=lambda a:a[0])
print('POIs',len(P))
for x,e,dm,dr in P:
    T=t(e);typ=next(f'{m}={T[m]}' for m in MAIN if m in T)
    miss=[a for a in('addr:street','addr:street:en','addr:city','addr:postcode') if a not in T]
    print(e['type'][0]+str(e['id']),e['user'][:8],T.get('name') or T.get('name:en') or '-',typ,'L'+T.get('level','?'),f'{dm}m',('ph ' if 'phone' in T else '')+(f"| st={T.get('addr:street')}" if 'addr:street' in T else '')+(' | miss '+str(len(miss)) if miss else ''))
