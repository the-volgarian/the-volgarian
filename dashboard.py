from datetime import date,timedelta
from collections import Counter
from pathlib import Path
from html import escape
import json,math,os,textwrap
from urllib.request import Request,urlopen
NAMES=['array-methods-ts','forum-project','giphy-project','quiz-project']
O='#5ebd7a'
B='#65cc84'
M='#55ab6f'
P=['#18301f','#264c31','#39744b','#55ab6f','#6ad78b']
def t(x,y,v,size=17,c='#78f39d',align='start',bold=False):
 return f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" fill="{c}" font-weight="{700 if bold else 400}">{escape(str(v))}</text>'
def box(x,y,w,h,c,edge='none'):
 return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{c}" stroke="{edge}"/>'
import re
def soft(name,s):
    if name=='projects':return s
    def mark(m):
        x,y,w,h=map(int,m.groups())
        if name=='activity' and w==13:
            i=0 if y in (203,218,233) else 1 if y in (128,143) else -1
        elif name=='languages' and w==18:
            i=2 if y in (116,137) else 3 if y in (242,263) else -1
        elif name=='calendar' and w==11 and y<200:
            i=4 if y in (137,151) and 340<x<610 else 5 if y==165 else -1
        elif name in NAMES and w==8:
            i=6+NAMES.index(name) if y!=39 else -1
        else:i=-1
        return m[0] if i<0 else m[0]+f' class="noise{i}"'
    s=re.sub(r'<rect x="(\d+)" y="(\d+)" width="(\d+)" height="(\d+)"',mark,s)
    css='@keyframes noise{0%,2.5%,100%{transform:translateX(0);opacity:1}0.75%{transform:translateX(3px);opacity:.73}1.5%{transform:translateX(-2px);opacity:.91}}'
    css+='@media (prefers-reduced-motion:no-preference){'
    for i,ms in enumerate([480,4420,2110,6220,1270,5240,3070,7010,3770,7500]):
        if f'noise{i}"' in s:css+=f'.noise{i}{{animation:noise 8s linear {ms}ms infinite}}'
    return '<style>'+css+'}</style>'+s

def terminal(name,s,w,h):
 cmd={'activity':'git shortlog','languages':'cloc --by-file','calendar':'04 / git log --graph','projects':'05 / ls ~/projects'}.get(name,'cd '+name)
 if name=='languages':cmd='languages --repos'
 if name=='activity':cmd='activity --year'
 if name=='calendar':cmd='git log --graph'
 if name=='projects':cmd='ls ~/projects'
 card=name in NAMES
 s=re.sub(r'<text [^>]+>[^<]*</text>','',s,count=1)
 s=s.replace('rx="2"','rx="0"').replace('Open a repository','[ click to open ]').replace('12 months / log scale','[ log scale ]').replace('by repository','[ primary ]')
 prefix={'calendar':'04','projects':'05'}.get(name,'~')
 header=t(20,38,prefix+' $',18,'#61c37e',bold=True)+t(78,38,cmd,19,B if card else O,bold=True)
 if name=='projects':
  header+='<style>@media(prefers-reduced-motion:no-preference){.cursor{animation:blink 1s steps(1) infinite}}@keyframes blink{50%{opacity:0}}</style><rect class="cursor" x="235" y="23" width="10" height="18" fill="#61c37e"/>'
 if not card and name!='projects':header+=t(16,60,'+'+'-'*int((w-55)/9.6)+'+',16,'#316340')
 return header+s

def save(name,h,s,w=1012):
 s=terminal(name,soft(name,s),w,h)
 Path('assets/'+name+'.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="Liberation Mono,Consolas,monospace"><rect width="100%" height="100%" rx="12" fill="#0d1b11"/>{s}</svg>')
def combine(activity, languages):
 return ('<svg xmlns="http://www.w3.org/2000/svg" width="1012" height="328" viewBox="0 0 1012 328" font-family="Liberation Mono,Consolas,monospace"><rect width="1012" height="328" rx="12" fill="#0d1b11"/><path d="M506 25v278" stroke="#1b3724"/>'+activity+'<g transform="translate(512 0)">'+languages+'</g></svg>')

def draw(nums,langs,days,total,repos,preview=False):
 s=t(28,42,'Activity',23,O,bold=True)+t(475,42,'12 months / log scale',15,M,'end')
 for i,(label,n) in enumerate(zip(['Commits','PRs','Issues','Stars','Repos'],nums)):
  x=65+i*93
  m=round(11*math.log1p(n)/math.log1p(max(1,*nums)))
  for j in range(11):
   for k in range(3):s+=box(x-21+15*k,233-15*j,13,13,P[1+min(3,j//3)] if j<m else '#132719')
  s+=t(x,234-15*m,n,18,B,'middle',True)+t(x,276,label,16,M,'middle')
 s+=t(28,308,'Stars and repos are current totals.',15,M)
 activity=terminal('activity',soft('activity',s),500,328)
 s=t(25,42,'Languages',23,O,bold=True)+t(473,42,'by repository',15,M,'end')
 pairs=Counter(langs).most_common()
 if len(pairs)>7:pairs=pairs[:6]+[('Other',sum(n for _,n in pairs[6:]))]
 colors=['#5fbf7c','#5ebd7a','#5fc07c','#52a56b','#4d9c65','#69d58a','#3f8053']
 start=acc=0
 for i,(name,n) in enumerate(pairs):
  acc+=n;end=round(100*acc/sum(langs.values()));y=94+30*i
  for j in range(start,end):s+=box(25+j%10*21,74+j//10*21,18,18,colors[i])
  s+=box(255,y-13,13,13,colors[i])+t(279,y,name[:14],16)+t(475,y,str(end-start)+'%',16,colors[i],'end')
  start=end
 s+=t(25,308,'1 square = 1%  /  primary language',15,M)
 languages=terminal('languages',soft('languages',s),500,328)
 Path('assets/activity-languages.svg').write_text(combine(activity,languages))
 first=min(days);last=max(days);origin=first-timedelta(days=(first.weekday()+1)%7)
 run=best=0;finish=first
 for day,v in sorted(days.items()):
  run=run+1 if v else 0
  if run>best:best=run;finish=day
 s=t(28,42,'04 / Contributions',23,O,bold=True)+t(978,42,first.strftime('%d %b %Y')+' - '+last.strftime('%d %b %Y'),16,M,'end')
 prev=-9
 for day,v in sorted(days.items()):
  col,row=divmod((day-origin).days,7)
  x=65+col*13
  if (day.day==1 or day==first) and col-prev>=4:
   s+=t(x,83,day.strftime('%b'),14,M);prev=col
  s+=box(x,95+row*14,11,12,P[min(4,v.bit_length())],O if best and 0<=(finish-day).days<best else 'none')
 for i,label in enumerate(['Mon','Wed','Fri']):s+=t(22,120+i*28,label,14,M)
 s+=box(780,73,1,160,'#20412a')+box(30,218,11,11,P[2],O)+t(53,229,'Longest streak',15,M)+t(496,229,'Less',14,M)
 for i,c in enumerate(P):s+=box(543+i*16,217,13,13,c)
 s+=t(632,229,'More',14,M)
 for i,(k,v) in enumerate([('Contributions',total),('Current streak',str(run)+' days'),('Longest streak',str(best)+' days')]):
  s+=t(806,82+61*i,k,16,M)+t(806,109+61*i,v,24,B if i!=2 else O,bold=True)
 s+=t(28,268,'Preview / approximate daily activity' if preview else 'GitHub contribution calendar',15,M)
 save('calendar',287,s)
 save('projects',68,t(28,43,'05 / Projects',23,O,bold=True)+t(976,42,'Open a repository',16,M,'end'))
 for key in NAMES:
  r=repos.get(key,{})
  lang=r.get('language') or '—'
  s=t(22,39,'> '+key,22,B,bold=True)+t(22,67,'github.com/the-volgarian/'+key,15,M)
  for i,line in enumerate(textwrap.wrap(textwrap.shorten(r.get('description') or '',width=82,placeholder='...'),44)[:2]):s+=t(22,99+i*22,line,16)
  s+=box(24,147,12,12, O if lang=='JavaScript' else B)+t(46,159,lang,16)+t(471,159,'* '+str(r.get('stargazers_count','-')),17,O,'end')
  for i in range(9):s+=box(443+i%3*10,19+i//3*10,8,8,P[1+(i+NAMES.index(key))%4])
  save(key,181,s,500)
def refresh(user,stars,repos):
 query='''{user(login:"the-volgarian"){contributionsCollection{totalCommitContributions totalPullRequestContributions totalIssueContributions contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}'''
 req=Request('https://api.github.com/graphql',json.dumps({'query':query}).encode(),{'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json'})
 with urlopen(req,timeout=30) as f:c=json.load(f)['data']['user']['contributionsCollection']
 cal=c['contributionCalendar']
 days={date.fromisoformat(d['date']):d['contributionCount'] for w in cal['weeks'] for d in w['contributionDays']}
 langs=Counter(r['language'] for r in repos if r['language'] and not r['fork'])
 draw([c['totalCommitContributions'],c['totalPullRequestContributions'],c['totalIssueContributions'],stars,user['public_repos']],langs,days,cal['totalContributions'],{r['name']:r for r in repos})
