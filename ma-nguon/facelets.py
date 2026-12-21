from sim import *
def idx_of(face, r, c):
    if face=='U': p=(c-1,1,r-1); n=(0,1,0)
    if face=='R': p=(1,1-r,1-c); n=(1,0,0)
    if face=='F': p=(c-1,1-r,1); n=(0,0,1)
    if face=='D': p=(c-1,-1,1-r); n=(0,-1,0)
    if face=='L': p=(-1,1-r,c-1); n=(-1,0,0)
    if face=='B': p=(1-c,1-r,-1); n=(0,0,-1)
    return sid(p,n)
ORDER=[idx_of(f,r,c) for f in 'URFDLB' for r in range(3) for c in range(3)]
def to_string(s): return ''.join(color(s,i) for i in ORDER)
if __name__=='__main__':
    s=apply(SOLVED.copy(),"R U F' L2 D B' R2 U' F D2 L B2 U R' F2")
    print(to_string(s))
