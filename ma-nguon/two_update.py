import json
from two import C
from two_arrows import pbl_svg, cll_svg
d=json.load(open('data_two.json'))
old={p['id']:p['alg'] for p in d['pbl']}
IMG=[("R U' R' U' F2 U' R U R' D R2",'trên chéo, dưới đã đúng'),("R U2 R' U' R U2 L' U R' U' L",'trên kề, dưới đã đúng'),
     ("R2 U' B2 U2 R2 U' R2",'trên kề, dưới kề'),("R2 F2 R2",'trên chéo, dưới chéo'),("R U' R F2 R' U R'",'trên kề, dưới chéo')]
pbl=[]
for a,lab in IMG:
    s=C.apply(C.solved.copy(),C.invert(a)); svg,t,b=pbl_svg(s)
    assert f'trên {t}, dưới {b}'==lab,(lab,t,b)
    alt=old.get('PBL '+lab)
    pbl.append(dict(id='PBL '+lab,grp='Ortega bước 3: PBL (hoán vị hai tầng)',alg=a,svg=svg,alt=(alt if alt and alt!=a else None)))
a=old['PBL trên chéo, dưới kề']
s=C.apply(C.solved.copy(),C.invert(a)); svg,t,b=pbl_svg(s); assert (t,b)==('chéo','kề'),(t,b)
pbl.append(dict(id='PBL trên chéo, dưới kề',grp='Ortega bước 3: PBL (hoán vị hai tầng)',alg=a,svg=svg,note='Hoặc lật cả khối (x2) rồi dùng ca "trên kề, dưới chéo".'))
d['pbl']=pbl
for c in d['cll']:
    s=C.apply(C.solved.copy(),C.invert(c['alg'])); c['svg']=cll_svg(s)
json.dump(d,open('data_two.json','w'),ensure_ascii=False)
print('pbl',len(pbl),'cll',len(d['cll']))
