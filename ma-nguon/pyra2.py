"""Extended Pyraminx notation: U L R B (2 layers), u l r b (tips), D / Dw (bottom 1 / 2 layers, clockwise seen from below),
[U] [L] [R] [B] whole-puzzle rotations (sign chosen below), primes."""
import pyra as P, numpy as np, math, re
def _perm_axis(axis_vec, sel_mask, ang):
    Rm=P.rot(axis_vec/np.linalg.norm(axis_vec), ang)
    new=P.CEN.copy(); new[sel_mask]=P.CEN[sel_mask]@Rm.T
    dest=P._match(new); Pm=np.arange(36)
    for i in range(36): Pm[dest[i]]=i
    assert sorted(Pm)==list(range(36)); return Pm
LAY={v:np.array([P.layer_of(i,v) for i in range(36)]) for v in 'ULRB'}
ROT_SIGN=+1   # [X] : +1 means same direction as X move
def token_perm(tok):
    m=re.fullmatch(r"(\[)?([ULRBDulrb])(w)?(\])?(')?",tok)
    br,L,w,_,pr=m.groups()
    cw=-2*math.pi/3
    if br:
        v=L; ang=cw*ROT_SIGN; mask=np.ones(36,bool); ax=P.V[v]
    elif L=='D':
        ax=-P.V['U']; ang=cw; mask=LAY['U']>=(1 if w else 2)
    elif L.islower():
        v=L.upper(); ax=P.V[v]; ang=cw; mask=LAY[v]==0
    else:
        v=L; ax=P.V[v]; ang=cw; mask=LAY[v]<=1
    if pr: ang=-ang
    return _perm_axis(ax,mask,ang)
def toks(alg): return re.findall(r"\[?[ULRBDulrb]w?\]?'?",alg)
def apply(s,alg):
    for t in toks(alg): s=s[token_perm(t)]
    return s
def inv_tok(t): return t[:-1] if t.endswith("'") else t+"'"
def invert(alg): return ' '.join(inv_tok(t) for t in reversed(toks(alg)))
