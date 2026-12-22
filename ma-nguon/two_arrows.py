import json, re, numpy as np, math
from two import C, SL, POS
from rendern import top_svg
def relabelU(s,b,face='U'):
    u=C.apply(C.solved.copy(),face*b); inv=np.argsort(u); return inv[s]
def layer_moves(s,y,face):
    """corner moves inside layer y, minimised over a final turn of that layer"""
    best=None
    for b in range(4):
        t=relabelU(s,b,face)
        mv={}
        for p in POS:
            if p[1]!=y: continue
            i=SL[p][0]; q=C.ST[t[i]][0]
            if q!=p: mv[p]=q
        if best is None or len(mv)<len(best): best=mv
    return best
def arrows_of(mv):
    res=[];seen=set()
    for a,b in mv.items():
        if (b,a) in seen: continue
        res.append((a,b,mv.get(b)==a)); seen.add((a,b))
    return res
def kind(mv):
    if not mv: return 'đã đúng'
    if len(mv)==2:
        (a,b)=list(mv)[:2]
        return 'chéo' if (a[0]!=b[0] and a[2]!=b[2]) else 'kề'
    return 'khác'
_u=[0]
def grid_svg(x0,label,fill,arr):
    out=[f'<text x="{x0+60}" y="18" text-anchor="middle" font-size="15" font-weight="800" font-family="sans-serif" fill="currentColor">{label}</text>']
    for r in range(2):
        for c in range(2):
            out.append(f'<rect x="{x0+c*60}" y="{28+r*60}" width="60" height="60" fill="{fill}" stroke="#1b2230" stroke-width="2.5"/>')
    _u[0]+=1; mid=f'pb{_u[0]}'
    out.append(f'<defs><marker id="{mid}" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="4" markerHeight="4" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#111"/></marker></defs>')
    for a,b,two in arr:
        def P(p): return (x0+30+(p[0]+1)/2*60, 58+(p[2]+1)/2*60)
        (x1,y1),(x2,y2)=P(a),P(b)
        dx,dy=x2-x1,y2-y1; L=math.hypot(dx,dy); ux,uy=dx/L,dy/L; sh=12
        x1+=ux*sh;y1+=uy*sh;x2-=ux*sh;y2-=uy*sh
        ms=f'marker-start="url(#{mid})" ' if two else ''
        out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#111" stroke-width="3.5" stroke-linecap="round" {ms}marker-end="url(#{mid})"/>')
    return ''.join(out)
def pbl_svg(s):
    top=layer_moves(s,1,'U'); bot=layer_moves(s,-1,'D')
    svg=('<svg viewBox="0 0 270 150" width="210" height="117" role="img" aria-hidden="true">'
         + grid_svg(4,'TRÊN','#ffd43b',arrows_of(top)) + grid_svg(146,'DƯỚI','#f8f9fa',arrows_of(bot)) + '</svg>')
    return svg, kind(top), kind(bot)
def cll_svg(s):
    mv=layer_moves(s,1,'U')
    return top_svg(C,s,'full',arrows=arrows_of(mv))
if __name__=='__main__':
    IMG=["R U' R' U' F2 U' R U R' D R2","R U2 R' U' R U2 L' U R' U' L","R2 U' B2 U2 R2 U' R2","R2 F2 R2","R U' R F2 R' U R'"]
    for a in IMG:
        s=C.apply(C.solved.copy(),C.invert(a)); svg,t,b=pbl_svg(s); print(a,'| trên',t,'| dưới',b)
