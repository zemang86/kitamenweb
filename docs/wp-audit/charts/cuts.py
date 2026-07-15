import csv,collections,statistics,json,re
rows=list(csv.DictReader(open('events.csv')))
g=[r for r in rows if r['tier']=='grassroots']
def games(r): return [x.strip() for x in r['games'].split('|') if x.strip()]
def amt(r):
    try: return float(r['prize_amount'])
    except: return None
def pct(a,p): return sorted(a)[min(len(a)-1,int(len(a)*p))]
O={}

# ---------- A4 football ----------
FB={'eFootball','EA Sports FC'}
fb=[r for r in g if FB & set(games(r))]
O['fb_unique']=len(fb)
O['fb_efootball']=sum(1 for r in g if 'eFootball' in games(r))
O['fb_eafc']=sum(1 for r in g if 'EA Sports FC' in games(r))
O['fb_both']=sum(1 for r in g if FB <= set(games(r)))
O['fb_online']=sum(1 for r in fb if r['kind']=='online')
O['fb_offline']=sum(1 for r in fb if r['kind']=='state')
for t in FB:
    a=[r for r in g if t in games(r)]
    on=sum(1 for r in a if r['kind']=='online')
    O[f'{t}_offline_pct']=round((1-on/len(a))*100)
O['fb_by_state']=collections.Counter(r['place'] for r in fb if r['kind']=='state').most_common()
fbp=[amt(r) for r in fb if r['prize_currency']=='RM' and amt(r)]
O['fb_prize_n']=len(fbp); O['fb_prize_median']=pct(fbp,0.5) if fbp else None
O['fb_top']=sorted([(amt(r),r['date_from'],r['venue'],r['name']) for r in fb if r['prize_currency']=='RM' and amt(r)],reverse=True)[:6]
O['fb_solo']=sum(1 for r in fb if len(games(r))==1)

# ---------- A5 Sarawak ----------
sw=[r for r in g if r['place']=='SARAWAK']
O['sw_n']=len(sw)
c=collections.Counter()
for r in sw:
    for t in games(r): c[t]+=1
O['sw_games']=c.most_common()
O['sw_inferred']=sum(1 for r in sw if r['state_inferred']=='yes')
CITY=['KUCHING','MIRI','SIBU','BINTULU','SAMARAHAN','SERIAN','SRI AMAN','MUKAH','KAPIT','LIMBANG','BAU','PADAWAN']
cc=collections.Counter()
for r in sw:
    hit=[x for x in CITY if re.search(r'\b'+x+r'\b',r['venue'].upper())]
    cc[hit[0] if hit else 'other/unstated']+=1
O['sw_cities']=cc.most_common()
swp=[amt(r) for r in sw if r['prize_currency']=='RM' and amt(r)]
O['sw_prize_n']=len(swp); O['sw_total']=sum(swp); O['sw_median']=pct(swp,0.5)
O['sw_top']=sorted([(amt(r),r['date_from'],r['venue'],r['name']) for r in sw if r['prize_currency']=='RM' and amt(r)],reverse=True)[:6]
O['sw_venues']=collections.Counter(r['venue'] for r in sw).most_common(6)
O['sw_pubg_online']=sum(1 for r in sw if 'PUBG Mobile' in games(r) and r['kind']=='online')
# national PUBGM share for contrast
pm=[r for r in g if 'PUBG Mobile' in games(r) and r['kind']=='state']
O['pubg_by_state']=collections.Counter(r['place'] for r in pm).most_common()

# ---------- A7 states ----------
phys=[r for r in g if r['kind']=='state']
st={}
for s,n in collections.Counter(r['place'] for r in phys).most_common():
    rs=[r for r in phys if r['place']==s]
    a=[amt(r) for r in rs if r['prize_currency']=='RM' and amt(r)]
    gc=collections.Counter()
    for r in rs:
        for t in games(r): gc[t]+=1
    st[s]={'n':n,'rm_n':len(a),'total':sum(a),'median':pct(a,0.5) if a else None,
           'top_games':gc.most_common(4),'inferred':sum(1 for r in rs if r['state_inferred']=='yes')}
O['states']=st
O['klang']=sum(1 for r in phys if r['place'] in ('SELANGOR','KUALA LUMPUR'))
O['phys_total']=len(phys)
json.dump(O,open('cuts.json','w'),indent=1)

print("=== A4 FOOTBALL ===")
print("unique football events:",O['fb_unique'],"| eFootball",O['fb_efootball'],"| EA FC",O['fb_eafc'],"| both",O['fb_both'])
print("football-only (no other title):",O['fb_solo'],"| offline",O['fb_offline'],"online",O['fb_online'])
print("EA FC offline%",O['EA Sports FC_offline_pct'],"| eFootball offline%",O['eFootball_offline_pct'])
print("prize n",O['fb_prize_n'],"median",O['fb_prize_median'])
print("by state:",O['fb_by_state'][:8])
print("top:",[(int(a),d,n[:40]) for a,d,v,n in O['fb_top']])
print()
print("=== A5 SARAWAK ===")
print("n",O['sw_n'],"| inferred",O['sw_inferred'],"| prize n",O['sw_prize_n'],"total",O['sw_total'],"median",O['sw_median'])
print("games:",O['sw_games'])
print("cities:",O['sw_cities'])
print("PUBGM online in swk:",O['sw_pubg_online'])
print("venues:",O['sw_venues'])
print("top:",[(int(a),d,n[:42]) for a,d,v,n in O['sw_top']])
print("PUBGM by state:",O['pubg_by_state'][:6])
print()
print("=== A7 STATES ===")
print("klang",O['klang'],"/",O['phys_total'])
for s,v in st.items(): print(f"  {s:16s} n={v['n']:3d} rm={v['rm_n']:2d} med={v['median']} inf={v['inferred']} {[f'{t} {c}' for t,c in v['top_games'][:3]]}")
