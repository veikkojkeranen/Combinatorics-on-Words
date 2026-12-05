"""Build ../LagFields_ForcedLettersAndMusic_ofTernaryAa2fWords.html from template.html."""
import json, statistics
from charts import growth_svg, hist_svg, portrait_svg, wheel_svg
def fnv(w):
    h=0x811c9dc5
    for ch in w.encode(): h^=ch; h=(h*16777619)&0xffffffff
    return format(h,'x')
codes=json.load(open('choicecodes.json')); fr=json.load(open('freedom.json'))
order=['aa2f25379','aa2f15796','aa2fr1928','aa2fr2107','aa2fr2392','aa2fr2500','aa2fr3140','aa2fr3252','aa2fr3268']
words={}
for k in order:
    w=open('../research_4to3/data/len%d.txt'%codes[k]['N']).read().split()[0]
    words[k]=dict(N=codes[k]['N'],code=codes[k]['code'],hash=fnv(w))
def pct(a,b): return '%.1f&nbsp;%%'%(100*a/b)
rows=[]
for k in order:
    c=fr[k]['counts']; N=fr[k]['N']
    rows.append(f'<tr><td class="w">{k}</td><td class="n">{N}</td><td class="n">{c[1]} ({pct(c[1],N)})</td><td class="n">{c[2]}</td><td class="n">{c[3]}</td><td class="n">{len(codes[k]["code"])}</td></tr>')
def lst(x): return ', '.join(map(str,x)) if x else '—'
krows=[f'<tr><td class="w">{k}</td>'+''.join(f'<td class="n">{lst(x)}</td>' for x in fr[k]['kill_right']+fr[k]['kill_left'])+'</tr>' for k in order]
res={}
for line in open('dfs_results.txt'):
    t=line.split(); res.setdefault(int(t[3]),[]).append(int(t[5]))
names={0:'random',1:'one-step look-ahead',2:'look-ahead with pressure'}
drows=[f'<tr><td>{names[m]}</td><td class="n">{int(statistics.median(v))}</td><td class="n">{round(statistics.mean(v))}</td><td class="n">{max(v)}</td></tr>' for m,v in sorted(res.items())]
hist,total,tail=hist_svg()
mut=json.load(open('mutation.json'))
desc={'aa2f25379':'position 1: b&nbsp;→ c','aa2f15796':'position 2: b&nbsp;→ a','aa2fr3268':'position 3267: a&nbsp;→ b'}
mrows=[f'<tr><td class="w">{k}</td><td class="n">{mut[k]["N"]}</td><td class="n">{mut[k]["near_misses"]}</td><td class="n">{2*mut[k]["N"]}</td><td class="n">{len(mut[k]["survive"])}</td><td>{desc.get(k,"—")}</td></tr>' for k in order]
mos=[]
for k in order:
    N=words[k]['N']; cols=200 if N>10000 else 100; cell=1 if N>10000 else 2
    mos.append(f'<figure class="mosaic"><div class="frame"><canvas data-mosaic="{k}" data-cols="{cols}" data-cell="{cell}" width="{cols*cell}" height="{(N//cols+1)*cell}" aria-label="Mosaic of {k}"></canvas></div><figcaption><b>{k}</b>, {cols} letters per row</figcaption></figure>')
mos_html='<div class="grid2">'+''.join(mos[:2])+'</div><div class="grid2" style="grid-template-columns:repeat(auto-fit,minmax(220px,1fr))">'+''.join(mos[2:])+'</div>'
cds=[]
for k in ['aa2f25379','aa2f15796','aa2fr3268']:
    L=len(words[k]['code']); cols=int(L**0.5)+1; cell=3 if L<5000 else 2
    cds.append(f'<figure class="code"><div class="frame"><canvas data-code="{k}" data-cols="{cols}" data-cell="{cell}" aria-label="Choice code of {k}"></canvas></div><figcaption><b>{k}</b>: {L} digits</figcaption></figure>')
opts=''.join(f'<option value="{k}" disabled>{k}</option>' for k in ['aa2fr1928','aa2fr2107','aa2fr2392','aa2fr2500','aa2fr3140','aa2fr3252','aa2fr3268','aa2f15796','aa2f25379'])
css=open('css_base.txt').read()
s=open('template.html').read()
for a,b in [('{{CSS}}',css),('{{GROWTH}}',growth_svg()),('{{HIST}}',hist),('{{HIST_TOTAL}}',str(total)),('{{HIST_TAIL}}',str(tail)),('{{TAILPCT}}','%.1f'%(100*tail/total)),
            ('{{FREEDOM_ROWS}}','\n'.join(rows)),('{{KILL_ROWS}}','\n'.join(krows)),('{{DFS_ROWS}}','\n'.join(drows)),('{{MOSAICS}}',mos_html),('{{CODES}}',''.join(cds)),
            ('{{OPTIONS}}',opts),('{{MUTATION_ROWS}}','\n'.join(mrows)),('{{WHEEL}}',wheel_svg()),('{{PORTRAIT_aa2f25379}}',portrait_svg('aa2f25379',25379)),('{{PORTRAIT_aa2fr3268}}',portrait_svg('aa2fr3268',3268)),('{{PORTRAIT_random3268}}',portrait_svg('random3268',3268)),('{{WORDS_JSON}}',json.dumps(words,separators=(',',':'))),('{{SCRIPT}}',open('page.js').read())]:
    assert a in s, a; s=s.replace(a,b)
assert '{{' not in s
open('../LagFields_ForcedLettersAndMusic_ofTernaryAa2fWords.html','w').write(s)
print(len(s))
