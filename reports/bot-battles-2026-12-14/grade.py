import json,glob,csv,collections,sys
SLOTS=['secondary','ability1','ability2','ultimate']
FLANK={'Sombra','Tracer','Genji','Reaper'}
def letter(s): return 'A' if s>=85 else 'B' if s>=70 else 'C' if s>=55 else 'D' if s>=40 else 'F'
def clamp(x): return max(0.0,min(1.0,x))
bots=[];matches=[]
keys=set()
for f in sorted(glob.glob('[0-9]*.json')):
    d=json.load(open(f)); mins=max(d['duration_s']/60,0.1)
    ms=[]
    for b in d['bots']:
        rm=b.get('role_metrics') or {}; keys|=set(rm)
        ab=b['abilities']; auth=[s for s in SLOTS if ab.get(s,{}).get('authored_ability_state')]
        used=[s for s in auth if ab[s].get('activations',0)>0]
        unused=[s for s in auth if s not in used]
        dpm=b['damage_dealt']/mins; hpm=b['healing_done']/mins
        role=b['role']
        if role=='Support': contrib=clamp((hpm+dpm)/350)
        elif role=='Tank': contrib=clamp(dpm/250)
        else: contrib=clamp(dpm/400)
        abil=len(used)/len(auth) if auth else 0.5
        alive=max(b['time_alive_s'],1); obj=clamp((b['time_near_objective_s']/alive)/0.3)
        rel=1.0
        if b['script_diagnostics']>0 or b['script_halted_ticks']>0: rel-=0.5
        if b['environmental_deaths']>0: rel-=0.25
        if b['stuck_events']>10: rel-=0.25
        rel=max(rel,0)
        score=40*contrib+30*abil+15*obj+15*rel
        fl=rm.get('flank_index'); front=rm.get('front_line_index_m'); share=rm.get('team_damage_taken_share')
        note=''
        if role=='Tank':
            lead = front is not None and front>=0 and (share or 0)>=0.2
            note='leads the team' if lead else 'plays behind the team'
            if not lead: score-=5
        if b['hero'] in FLANK and fl is not None:
            note='flanks' if fl>=0.3 else 'does not flank'
        score=max(0,min(100,score))
        row=dict(match=d['name'],map=d['map']['name'],mode=d['mode'],team='Blue' if b['team']==0 else 'Red',hero=b['hero'],role=role,difficulty=b['difficulty'],
          kills=b['kills'],deaths=b['deaths'],damage=round(b['damage_dealt']),healing=round(b['healing_done']),
          abilities_used=len(used),abilities_available=len(auth),never_used=(' / '.join(unused) or 'none') if auth else 'not measurable',
          ultimates=b['ultimate_uses'],objective_share=round(b['time_near_objective_s']/alive,2),
          front_line_m='' if front is None else round(front,1),damage_taken_share='' if share is None else round(share,2),
          flank_index='' if fl is None else round(fl,2),stuck=b['stuck_events'],faults=b['script_diagnostics'],role_note=note,score=round(score),grade=letter(score))
        bots.append(row); ms.append(score)
    o=d['objective']; kind=o['kind']; od=o.get(kind,{})
    kb=d['teams'][0]['kills']; kr=d['teams'][1]['kills']
    w=d['outcome'].get('winner'); avg=sum(ms)/len(ms)
    mscore=avg
    if kb+kr==0: mscore=min(mscore,20)
    if not d['outcome'].get('finished'): mscore-=10
    mscore=max(0,mscore)
    parts=[]
    cap=o.get('capture'); esc=o.get('escort')
    if cap: parts.append(f"{cap.get('points_captured',0)} of {cap.get('points',0)} points taken")
    if esc: parts.append(f"payload {esc.get('payload_distance_m',0):.0f} of {esc.get('track_length_m',0):.0f} m")
    if kind=='control': parts.append('rounds '+'-'.join(str(x) for x in o.get('round_wins',[])))
    prog=', '.join(parts)
    matches.append(dict(match=d['name'],map=d['map']['name'],mode=d['mode'],difficulty=' vs '.join(d['difficulty']) if isinstance(d['difficulty'],list) else d['difficulty'],
      winner={0:'Blue',1:'Red'}.get(w,'none'),finished='yes' if d['outcome'].get('finished') else 'no',minutes=round(mins,1),kills_blue=kb,kills_red=kr,objective=prog,
      bots_failing=sum(1 for s in ms if s<40),avg_bot_score=round(avg),score=round(mscore),grade=letter(mscore)))
H=collections.defaultdict(list)
for b in bots: H[b['hero']].append(b)
heroes=[]
for h,rs in sorted(H.items()):
    n=len(rs); sc=sum(r['score'] for r in rs)/n
    nu=collections.Counter(x for r in rs for x in r['never_used'].split(' / ') if x not in('none',))
    never=[k for k,v in nu.items() if v==n]
    fl=[r['flank_index'] for r in rs if r['flank_index']!='']; fr=[r['front_line_m'] for r in rs if r['front_line_m']!='']
    heroes.append(dict(hero=h,role=rs[0]['role'],games=n,kills_per_game=round(sum(r['kills'] for r in rs)/n,1),deaths_per_game=round(sum(r['deaths'] for r in rs)/n,1),
      damage_per_game=round(sum(r['damage'] for r in rs)/n),healing_per_game=round(sum(r['healing'] for r in rs)/n),
      ability_use_rate=round(sum(r['abilities_used'] for r in rs)/max(1,sum(r['abilities_available'] for r in rs)),2),
      never_used_in_any_game=' / '.join(never) or 'none',ultimates_per_game=round(sum(r['ultimates'] for r in rs)/n,1),
      objective_share=round(sum(r['objective_share'] for r in rs)/n,2),front_line_m=round(sum(fr)/len(fr),1) if fr else '',flank_index=round(sum(fl)/len(fl),2) if fl else '',
      faults=sum(r['faults'] for r in rs),score=round(sc),grade=letter(sc)))
def w(name,rows):
    with open(name,'w',newline='',encoding='utf-8') as f:
        wr=csv.DictWriter(f,fieldnames=list(rows[0].keys())); wr.writeheader(); wr.writerows(rows)
out=sys.argv[1]
w(out+'/matches.csv',matches); w(out+'/heroes.csv',heroes); w(out+'/bots.csv',bots)
print('role_metric keys',keys)
for m in matches: print(m['match'][:28].ljust(28),m['winner'].ljust(5),m['kills_blue'],m['kills_red'],m['objective'][:40].ljust(40),m['avg_bot_score'],m['grade'])
print()
for h in sorted(heroes,key=lambda r:-r['score']): print(h['hero'].ljust(14),h['role'][:3],h['games'],h['damage_per_game'],h['healing_per_game'],h['ability_use_rate'],h['never_used_in_any_game'][:30].ljust(30),h['front_line_m'],h['flank_index'],h['score'],h['grade'])
