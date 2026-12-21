import pyra as P, numpy as np, math, json
from pyra_ll import TIP, NONTIP
_u=[0]
def arc_arrow(v, cnt, Pfn, radius=0.42, depth=2):
    ax=P.V[v]/np.linalg.norm(P.V[v])
    # start point: on the vertex axis below the vertex, offset sideways
    base=P.V[v]*((0.62 if v=='U' else 0.5) if depth==2 else 0.85)
    perp=np.cross(ax,[0,0,1.0]);
    if np.linalg.norm(perp)<1e-3: perp=np.cross(ax,[1.0,0,0])
    perp/=np.linalg.norm(perp)
    sign=-1 if cnt==1 else 1  # clockwise seen from outside = negative angle
    pts=[]
    for k in range(25):
        th=sign*math.radians(25+k*5)
        q=base+(P.rot(ax,th)@perp)*(radius if v=='U' else 0.5)*(0.6 if depth==1 else 1)
        pts.append(Pfn(q*1.08))
    _u[0]+=1; mid=f'pa{_u[0]}'
    d='M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in pts)
    return (f'<defs><marker id="{mid}" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="3.2" markerHeight="3.2" orient="auto"><path d="M0 0L10 5L0 10z" fill="#1f5fbf"/></marker></defs>'
            f'<path d="{d}" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="#1f5fbf" stroke-width="4.5" stroke-linecap="round" marker-end="url(#{mid})"/>')
def note_svg(tok, size=140):
    v=tok[0].upper(); tip=tok[0].islower(); cnt=2 if tok.endswith("'") else 1
    depth=1 if tip else 2
    lay=lambda i: P.layer_of(i,v) < depth
    s=P.SOLVED
    # view from above for U/u; for L/R/B use the same top view (vertex at a corner)
    def P2(p): return (100+p[0]*70, 108+p[2]*70)
    out=[f'<svg viewBox="22 30 156 140" width="{size}" height="{size*140/156:.0f}" role="img" aria-label="{tok}">']
    for i,(f,c,tri) in enumerate(P.ST):
        if f=='D': continue
        col='#f4b63f' if lay(i) else '#ece8df'
        pts=' '.join(f'{P2(q)[0]:.1f},{P2(q)[1]:.1f}' for q in tri)
        out.append(f'<polygon points="{pts}" fill="{col}" stroke="#1b2230" stroke-width="1.6" stroke-linejoin="round"/>')
    out.append(arc_arrow(v,cnt,P2,depth=depth))
    out.append('</svg>')
    return ''.join(out)
def case_svg(alg,size=140):
    s=P.apply(P.SOLVED.copy(),P.invert(alg))
    return P.top_svg(s,size,gray_fn=lambda i: i in TIP)
if __name__=='__main__':
    import subprocess
    from PIL import Image
    ll=json.load(open('pyra_ll.json'))
    svgs=[note_svg(t,200) for t in ['U',"U'",'L','R','B','u','r']]+[case_svg(a,200) for k,a in ll.items() if k!='none|0']
    for i,sv in enumerate(svgs):
        open(f'/tmp/p{i}.svg','w').write(sv); subprocess.run(['rsvg-convert','-b','white',f'/tmp/p{i}.svg','-o',f'/tmp/p{i}.png'],check=True)
    ims=[Image.open(f'/tmp/p{i}.png') for i in range(len(svgs))]
    w,h=ims[0].size; c=Image.new('RGB',(w*6,h*2),'white')
    for k,im in enumerate(ims): c.paste(im,((k%6)*w,(k//6)*h))
    c.save('pyra_test.png')
