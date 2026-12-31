#!/usr/bin/env python3
"""After a mapper's corrections: make the shop list on the site follow OSM.   python3 sync_shops.py s588 [s588_R17 ...]
Fetch OSM first ("osm shops and streets"). The numbers behind the section are shops to take off the list (not a shop, or now on the building).
Matches by distance, so read the lines "far". Shops without a name get their OSM number ("node"), or the home page shows them as missing. Then commit sections/ on main."""
import json,math,sys
ID,*DROP=sys.argv[1:]
X=[e for e in json.load(open(f'data/around_{ID}.json')) if e['type']=='node' and e.get('tags',{}).get('check_date') and 'addr:street' in e['tags']]
p=f'shop_mapper/sections/{ID}/shops.json';S=[s for s in json.load(open(p)) if s['id'] not in DROP]
pr=sorted((math.hypot((s['lat']-e['lat'])*111195,(s['lon']-e['lon'])*90400),i,j) for i,s in enumerate(S) for j,e in enumerate(X));m={};u=set()
for d,i,j in pr:
    if i not in m and j not in u: m[i]=(j,d);u.add(j)
for i,s in enumerate(S):
    e=X[m[i][0]];t=e['tags']
    if m[i][1]>5: print('far',s['id'],s['name'],t.get('name'),round(m[i][1]))
    for k in('name','name:ckb','name:ar','name:en','level','phone','mapillary','check_date'): s[k]=t.get(k,'')
    s['lat'],s['lon']=e['lat'],e['lon']
    if not s['name']: s['node']=e['id']
    s['tag']=next(f'{k}={t[k]}' for k in('shop','amenity','office','tourism','leisure','healthcare','craft') if k in t)
json.dump(S,open(p,'w'),ensure_ascii=False,separators=(',',':'));print(len(S),'shops,',len(X)-len(u),'points unused')
