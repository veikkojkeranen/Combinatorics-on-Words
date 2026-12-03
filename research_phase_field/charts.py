"""SVG charts for the page (theme colours come from CSS variables)."""
import json, math
def growth_svg():
    g=json.load(open('growth.json'))
    W,H,L,R,T,B=760,330,62,150,16,46
    x0,x1=math.log10(2),math.log10(4000); y0,y1=math.log10(1.5),math.log10(80)
    X=lambda n:L+(math.log10(n)-x0)/(x1-x0)*(W-L-R); Y=lambda v:H-B-(math.log10(v)-y0)/(y1-y0)*(H-T-B)
    s=[f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Root mean square of |z_n| against the lag n, log-log">']
    for n in [2,5,10,20,50,100,200,500,1000,2000]:
        s.append(f'<line x1="{X(n):.1f}" x2="{X(n):.1f}" y1="{T}" y2="{H-B}" stroke="var(--rule)"/><text x="{X(n):.1f}" y="{H-B+18}" text-anchor="middle" font-size="12">{n}</text>')
    for v in [2,5,10,20,50]:
        s.append(f'<line x1="{L}" x2="{W-R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="var(--rule)"/><text x="{L-8}" y="{Y(v)+4:.1f}" text-anchor="end" font-size="12">{v}</text>')
    s.append(f'<text x="{(L+W-R)/2}" y="{H-6}" text-anchor="middle" font-size="12.5">lag n</text>')
    s.append(f'<text x="16" y="{(T+H-B)/2}" text-anchor="middle" font-size="12.5" transform="rotate(-90 16 {(T+H-B)/2})">rms |zₙ(i)|</text>')
    series=[('aa2f25379','var(--accent)','',2.2),('aa2f15796','var(--hl)','',1.6),('aa2fr3268','var(--lc)','',1.6),('random25379','var(--ink-soft)','5 4',1.6)]
    for k,(name,col,dash,wd) in enumerate(series):
        d=g[name]; pts=[(n,v) for n,v in zip(d['n'],d['rms']) if n<=4000 and n<= len(name)*0+ (25379//8 if '25379' in name else (15796//8 if '15796' in name else 3268//4))]
        path='M'+' L'.join(f'{X(n):.1f},{Y(v):.1f}' for n,v in pts)
        s.append(f'<path d="{path}" fill="none" stroke="{col}" stroke-width="{wd}" stroke-dasharray="{dash}"/>')
        n,v=pts[-1]; s.append(f'<text x="{X(n)+6:.1f}" y="{Y(v)+4+(-7 if name=="aa2f15796" else 0)+(8 if name=="random25379" else 0):.1f}" font-size="12" style="fill:{col}">{name if name!="random25379" else "random word"}</text>')
    s.append('</svg>'); return ''.join(s)
def hist_svg():
    h=json.load(open('forcing.json'))['aa2f25379']['hist']
    total=sum(h); K=40
    W,H,L,R,T,B=760,300,62,20,16,46
    vmax=16000
    bw=(W-L-R)/(K-1)
    X=lambda n:L+(n-2)*bw; Y=lambda v:H-B-v/vmax*(H-T-B)
    s=[f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Histogram of the smallest forcing lag in aa2f25379">']
    for v in [0,4000,8000,12000,16000]:
        s.append(f'<line x1="{L}" x2="{W-R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="var(--rule)"/><text x="{L-8}" y="{Y(v)+4:.1f}" text-anchor="end" font-size="12">{v}</text>')
    for n in range(2,K+1):
        v=h[n] if n<len(h) else 0
        lab = n if n<K else f'≥{K}'
        if n==K: v=sum(h[K:])
        s.append(f'<rect x="{X(n)+1:.1f}" y="{Y(v):.1f}" width="{bw-2:.1f}" height="{H-B-Y(v):.1f}" fill="{"var(--hl)" if n==K else "var(--accent)"}"><title>lag {lab}: {v}</title></rect>')
        if n in (2,3,5,10,15,20,25,30,35) or n==K:
            s.append(f'<text x="{X(n)+bw/2:.1f}" y="{H-B+18}" text-anchor="middle" font-size="12">{lab}</text>')
    s.append(f'<text x="{(L+W-R)/2}" y="{H-6}" text-anchor="middle" font-size="12.5">smallest lag n of an abelian square that the letter would complete</text>')
    s.append('</svg>'); return ''.join(s), total, sum(h[K:])
if __name__=='__main__':
    print(len(growth_svg()), hist_svg()[1:])
