#!/usr/bin/env python3
"""Render self-contained profile SVGs. Uses public GitHub contribution data unless a PROFILE_TOKEN is supplied."""
import argparse, datetime as dt, html, json, math, os, pathlib, urllib.request
ROOT=pathlib.Path(__file__).resolve().parents[1]
ASSETS=ROOT/'assets'
ASSETS.mkdir(exist_ok=True)
INK='#f8f5ff'; MUTED='#c6b9e5'; LIME='#c6ff38'; PURPLE='#b875fa'
def esc(x): return html.escape(str(x),quote=True)
def label(x,y,t,size=22,color=INK,weight=500,extra=''):
    return f'<text x="{x}" y="{y}" font-family="Arial, Helvetica, sans-serif" font-size="{size}" font-weight="{weight}" fill="{color}" {extra}>{esc(t)}</text>'
def svg(w,h,body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs>
<linearGradient id="space" x2="1" y2="1"><stop stop-color="#120a26"/><stop offset=".52" stop-color="#0b0719"/><stop offset="1" stop-color="#211033"/></linearGradient>
<linearGradient id="glass" x2=".85" y2="1"><stop stop-color="#43285b" stop-opacity=".85"/><stop offset=".38" stop-color="#231633" stop-opacity=".9"/><stop offset=".86" stop-color="#120a23" stop-opacity=".97"/><stop offset="1" stop-color="#49206d" stop-opacity=".95"/></linearGradient>
<linearGradient id="edge" x2="1" y2="1"><stop stop-color="#e8abff"/><stop offset=".47" stop-color="#7650ab"/><stop offset="1" stop-color="#c061ff"/></linearGradient>
<linearGradient id="bronze" x2=".9" y2="1"><stop stop-color="#ffeab0"/><stop offset=".22" stop-color="#e9a65a"/><stop offset=".57" stop-color="#945125"/><stop offset=".8" stop-color="#ffca7e"/><stop offset="1" stop-color="#925027"/></linearGradient>
<linearGradient id="silver" x2=".8" y2="1"><stop stop-color="#fff"/><stop offset=".25" stop-color="#abb9df"/><stop offset=".52" stop-color="#6f749a"/><stop offset=".78" stop-color="#eef2ff"/><stop offset="1" stop-color="#71769e"/></linearGradient>
<radialGradient id="glow"><stop stop-color="#a44bff" stop-opacity=".30"/><stop offset="1" stop-color="#a44bff" stop-opacity="0"/></radialGradient>
<filter id="shadow" x="-.3" y="-.3" width="1.6" height="1.8"><feDropShadow dx="0" dy="5" stdDeviation="5" flood-color="#000" flood-opacity=".55"/></filter>
</defs>{body}</svg>'''
def card(x,y,w,h,r=18):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="url(#glass)" stroke="url(#edge)" stroke-width="1.7"/><rect x="{x+3}" y="{y+3}" width="{w-6}" height="{h-6}" rx="{r-3}" fill="none" stroke="#c67bfc" stroke-opacity=".12"/><path d="M{x+r} {y+2} H{x+w-r}" stroke="#e0adff" stroke-opacity=".32" stroke-width="2" stroke-linecap="round"/>'
def save(name,content):
    (ASSETS/name).write_text(content,encoding='utf-8')
def icon(kind,x,y):
    path={'repos':'<path d="M3 16 24 5l21 11-21 11zM3 25l21 11 21-11M3 34l21 11 21-11"/>',
    'activity':'<rect x="6" y="10" width="38" height="34" rx="5"/><path d="M15 4v13M35 4v13M6 21h38M15 28h2m8 0h2m8 0h2M15 36h2m8 0h2"/>',
    'network':'<circle cx="10" cy="10" r="5"/><circle cx="10" cy="39" r="5"/><circle cx="38" cy="14" r="5"/><path d="M10 15v19M38 19c0 11-13 11-28 11"/>',
    'check':'<circle cx="25" cy="25" r="20"/><path d="m15 25 7 8 13-16"/>'}[kind]
    c=LIME if kind=='check' else PURPLE
    return f'<g transform="translate({x} {y}) scale(.85)" fill="none" stroke="{c}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round">{path}</g>'
def stats(d):
    # The profile export includes account-owner-visible aggregate repository totals.
    # GitHub's workflow token can see only public repository metadata, so never
    # silently replace these totals with the smaller public-only values.
    vals=[
        ('repos','61','Repositories · snapshot',f"{d['repos']:,} public repositories" if d.get('live') else ''),
        ('activity',f"{d['total']:,}",'Annual contributions','Live GitHub activity' if d.get('live') else ''),
        ('network','87','Contributed repos · snapshot',f"{d['contributed']:,} visible with commits" if d.get('live') else ''),
        ('check',f"{d['commit_pct']}%",'Commit activity','Visible activity' if d.get('live') else ''),
    ]
    b='<rect x="0" y="0" width="1120" height="148" rx="22" fill="url(#space)"/>'
    for i,(key,v,line,detail) in enumerate(vals):
        x=10+i*277
        b+=card(x,10,269,114,16)+icon(key,x+18,23)+label(x+78,56,v,34,LIME if key=='check' else INK,800)
        b+=label(x+17,83 if detail else 94,line,17,MUTED,600)
        if detail:b+=label(x+17,105,detail,14,'#a99ac9',500)
    note='Repository totals: profile snapshot 2026-12-28'
    if d.get('live'):note+=' · Live activity updated '+d['date']
    b+=label(1100,140,note,12,'#a69abf',400,'text-anchor="end"')
    save('stats.svg',svg(1120,148,b))
def trophy(x,y,metal):
    return f'''<g transform="translate({x} {y})">
<ellipse cx="65" cy="112" rx="46" ry="8" fill="#000" opacity=".4"/>
<path d="M33 20H13Q10 53 43 62M97 20h20q3 33-30 42" fill="none" stroke="url(#{metal})" stroke-width="8" stroke-linecap="round"/>
<path d="M32 15h66l-6 34Q88 72 65 78 42 72 38 49z" fill="url(#{metal})" stroke="#fff" stroke-opacity=".48" stroke-width="1.5"/>
<path d="M45 21h10l-7 33q-7-8-3-33" fill="#fff" opacity=".32"/>
<path d="M59 73h12v22l19 10v7H40v-7l19-10z" fill="url(#{metal})" stroke="#fff" stroke-opacity=".25"/>
<path d="m65 31 5 10 11 1-8 8 2 11-10-5-10 5 2-11-8-8 11-1z" fill="#fff" opacity=".65"/>
<path d="M26 14h78v6H26z" fill="url(#{metal})"/>
</g>'''
def awards():
    b='<rect width="1120" height="214" rx="22" fill="url(#space)"/>'+card(10,10,1100,194,20)
    b+=label(36,45,'Competition achievements',25,INK,700)
    b+='<path d="M560 64v118" stroke="#8850b5" stroke-opacity=".55"/>'
    for x,place,name,sub,metal in [(35,'3rd Place','TURK-META SENSE','Engineering competition','bronze'),(585,'4th Place','TEKNOFEST','Technology competition','silver')]:
        b+=trophy(x,64,metal)+label(x+145,99,place,28,LIME,800)+label(x+145,135,name,26,INK,800)+label(x+145,165,sub,18,MUTED,500)
    save('achievements.svg',svg(1120,214,b))
def tech():
    b='<rect width="1120" height="216" rx="22" fill="url(#space)"/>'+card(10,10,1100,196,20)+label(36,45,'Tech stack',25,INK,700)
    # Text chips are self-contained and remain readable with no third-party image hosts.
    groups=[('BACKEND',['Node.js','FastAPI','PostgreSQL','Redis','RabbitMQ','Spring Boot']),('AI & ML',['Python','PyTorch','LangChain','TensorFlow','Hugging Face']),('ENGINEERING',['TypeScript','React','Docker','Git'])]
    for i,(group,items) in enumerate(groups):
        y=78+i*43
        b+=label(38,y+18,group,15,'#c5a6ed',700)
        x=188
        for t in items:
            w=25+len(t)*9.4
            b+=f'<rect x="{x}" y="{y-5}" width="{w}" height="33" rx="9" fill="#a47cd4" fill-opacity=".13" stroke="#bb87f5" stroke-opacity=".52"/>'
            b+=label(x+w/2,y+17,t,17,INK,600,'text-anchor="middle"')
            x+=w+9
    save('tech-stack.svg',svg(1120,216,b))
def button(name,caption,kind='primary'):
    width=220 if kind=='primary' else 180
    fill=LIME if kind=='primary' else '#2e1c47'
    stroke='#dcff7e' if kind=='primary' else '#a367dd'
    txt='#101707' if kind=='primary' else INK
    b=f'<rect x="2" y="2" width="{width-4}" height="44" rx="22" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/><path d="M20 5H{width-20}" stroke="#fff" stroke-opacity=".18" stroke-width="2" stroke-linecap="round"/>'
    b+=label(width/2,31,caption,19,txt,700,'text-anchor="middle"')
    save(name,svg(width,48,b))
def graph(d):
    days=sorted(d['days'],key=lambda z:z['date'])
    first=dt.date.fromisoformat(days[0]['date']); sunday=first-dt.timedelta(days=(first.weekday()+1)%7)
    # Isometric projection: week axis runs horizontally, weekday axis recedes down-right.
    b='<rect width="1120" height="330" rx="22" fill="url(#space)"/>'+card(10,10,1100,310,20)
    b+=label(36,48,'Contribution galaxy',28,INK,700)+label(36,78,'Past-year activity · isometric view',17,MUTED,500)
    b+=label(1082,51,f"{d['total']:,}",32,LIME,800,'text-anchor="end"')+label(1082,75,'contributions',15,MUTED,500,'text-anchor="end"')
    pal=[('#231632','#39234d','#4b3260'),('#4a296f','#6d3e98','#8c53b4'),('#7039a7','#9b58d1','#bd80f2'),('#7650bc','#b47bff','#d1a9ff'),('#8ebd28','#b8ee3c','#d9ff78')]
    # Draw back to front; scalar height makes high-volume days visibly taller.
    indexed=[]
    for z in days:
        day=dt.date.fromisoformat(z['date']); pos=(day-sunday).days; week,row=divmod(pos,7)
        indexed.append((week,row,z))
    for week,row,z in sorted(indexed,key=lambda q:(q[1],q[0])):
        x=38+week*18+row*15; y=198-row*7+row*17
        n=z['count']; level=max(0,min(4,z.get('level',0)))
        high=3 if n==0 else min(100, 12+14*math.log2(n+1))
        f,s,t=pal[level]; dx=15; dy=7; w=13
        # All bar heights are derived from real contribution counts; tooltips contain date and count.
        points=lambda a:' '.join(f'{u:.1f},{v:.1f}' for u,v in a)
        top=[(x,y-high),(x+w,y-high),(x+w+dx,y-high-dy),(x+dx,y-high-dy)]
        front=[(x,y),(x+w,y),(x+w,y-high),(x,y-high)]
        side=[(x+w,y),(x+w+dx,y-dy),(x+w+dx,y-high-dy),(x+w,y-high)]
        b+=f'<g><title>{esc(z["date"])}: {n} contributions</title><polygon points="{points(front)}" fill="{f}"/><polygon points="{points(side)}" fill="{s}"/><polygon points="{points(top)}" fill="{t}" stroke="#e7e0ff" stroke-opacity=".12" stroke-width=".4"/></g>'
    # Real month starts from calendar, not invented labels.
    months={}
    for week,row,z in indexed:
        dd=dt.date.fromisoformat(z['date'])
        if dd.day<=7: months.setdefault((dd.year,dd.month),(week,dd.strftime('%b')))
    used=-50
    for week,m in months.values():
        xx=42+week*18
        if xx-used>48:b+=label(xx,285,m,14,MUTED,500);used=xx
    b+=label(35,308,'Less',13,MUTED)
    for i,(_,_,t) in enumerate(pal):b+=f'<rect x="{85+i*19}" y="295" width="14" height="14" rx="3" fill="{t}"/>'
    b+=label(184,308,'More',13,MUTED)+label(1083,308,('Updated ' if d.get('live') else 'Snapshot · ')+d['date'],13,MUTED,400,'text-anchor="end"')
    save('contributions-3d.svg',svg(1120,330,b))
def fetch():
    token=os.environ.get('PROFILE_TOKEN') or os.environ.get('GH_TOKEN')
    if not token:raise RuntimeError('GitHub token required for live refresh')
    query='''query($login:String!){ user(login:$login){ repositories(ownerAffiliations:OWNER,privacy:PUBLIC,first:1){totalCount} contributionsCollection{ totalCommitContributions totalIssueContributions totalPullRequestContributions totalPullRequestReviewContributions totalRepositoriesWithContributedCommits contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount contributionLevel } } } } } }'''
    req=urllib.request.Request('https://api.github.com/graphql',data=json.dumps({'query':query,'variables':{'login':'yenererr'}}).encode(),headers={'Authorization':'Bearer '+token,'Content-Type':'application/json','User-Agent':'yenererr-profile-renderer'})
    with urllib.request.urlopen(req,timeout=45) as response:data=json.load(response)
    if data.get('errors'):raise RuntimeError(str(data['errors']))
    u=data['data']['user']; c=u['contributionsCollection']; cal=c['contributionCalendar']
    levels={'NONE':0,'FIRST_QUARTILE':1,'SECOND_QUARTILE':2,'THIRD_QUARTILE':3,'FOURTH_QUARTILE':4}
    days=[{'date':x['date'],'count':x['contributionCount'],'level':levels[x['contributionLevel']]} for w in cal['weeks'] for x in w['contributionDays']]
    total=sum(c[x] for x in ('totalCommitContributions','totalIssueContributions','totalPullRequestContributions','totalPullRequestReviewContributions'))
    return {'repos':u['repositories']['totalCount'],'total':cal['totalContributions'],'contributed':c['totalRepositoriesWithContributedCommits'],'commit_pct':round(100*c['totalCommitContributions']/max(1,total)),'date':dt.date.today().isoformat(),'days':days,'live':True}
def main():
    p=argparse.ArgumentParser();p.add_argument('--snapshot',type=pathlib.Path); a=p.parse_args()
    d=json.loads(a.snapshot.read_text()) if a.snapshot else fetch()
    stats(d);graph(d);awards();tech();button('cv.svg','↓  Download CV  ↗');button('cv-request.svg','✉  Request CV');button('linkedin.svg','LinkedIn  ↗','secondary');button('huggingface.svg','Hugging Face  ↗','secondary');button('email.svg','Email  ↗','secondary')
if __name__=='__main__':main()
