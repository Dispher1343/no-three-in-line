from pathlib import Path
import csv,math,json,sys,hashlib,itertools,gzip,re
R=Path(__file__).resolve().parent
def need(x,why):
    if not x:raise ValueError(str(why))
def data(name):
    with (R/name).open(encoding='utf8',newline='') as f:return list(csv.DictReader(f))

def parse(path,n):
    lines=path.read_text().splitlines();need(lines[0]==f'x = {n}, y = {n}',path)
    body=''.join(lines[1:]);need(re.fullmatch(r'(?:[0-9]*[bo$])*!',body),path)
    x=y=0;p=[]
    for k,c in re.findall(r'(\d*)([bo$])',body):
        k=int(k or 1)
        if c=='$':y+=k;x=0;continue
        if c=='o':p.extend((x+i,y) for i in range(k))
        x+=k
    need(len(p)==len(set(p)) and all(0<=min(t)<=max(t)<n for t in p),path);return set(p)
def check(a):
    a=sorted(a);gcd=math.gcd
    for i,(x,y) in enumerate(a):
        seen=set()
        for u,v in a[i+1:]:
            dx=u-x;dy=v-y;g=gcd(dx,dy);key=(dx//g,dy//g)
            if key in seen:raise ValueError(('collinear',x,y,key))
            seen.add(key)

from urllib.request import urlopen
W=R/'work';W.mkdir(exist_ok=True);(W/'rle').mkdir(exist_ok=True)
# Freeze both the board inputs and the pre-submission reference catalogue.
REVISION='dc1d869f4a43aed2c3800d18600cd6993ffbba18'
BASE=f'https://raw.githubusercontent.com/ThomasPrellberg/ntil/{REVISION}/docs/'
def source(name,expected):
    p=W/name
    if not p.is_file():
        if '--fetch' not in sys.argv:raise SystemExit(f'Provide {p} or pass --fetch')
        with urlopen(BASE+name,timeout=30) as f:b=f.read(5000000)
        need(hashlib.sha256(b).hexdigest()==expected,'upstream changed: '+name)
        p.parent.mkdir(exist_ok=True);p.write_bytes(b)
    need(hashlib.sha256(p.read_bytes()).hexdigest()==expected,'snapshot digest: '+name)
    return p

def encode(n,pts):
    lines=[f'x = {n}, y = {n}'];line='';x=y=0
    for u,v in sorted(pts,key=lambda p:(p[1],p[0])):
        if y!=v:x=0
        for k,c in ((v-y,'$'),(u-x,'b'),(1,'o')):
            if not k:continue
            tok=(str(k) if k>1 else '')+c
            if len(line)+len(tok)>68:lines.append(line);line=''
            line+=tok
        x=u+1;y=v
    return '\n'.join(lines+[line+'!'])+'\n'

sample_only='--sample' in sys.argv
rows=data('index.csv');sources=data('sources.csv');full={};changes={};sample={}
hashes=json.loads((R/'sources.json').read_bytes());depths=[53,72,116,222,423,727,1034]
inputs=[]
for rec,depth in zip(sources,depths):
    r=int(rec['parent'])
    if sample_only and r!=2000:continue
    raw=source(f'boards/{r}.rle',hashes[str(r)])
    pts=sorted(parse(raw,r),key=lambda p:(p[1],p[0]));need(len(pts)==int(rec['points']),r)
    inputs.append(f'{r} {depth} {len(pts)}');inputs.extend(f'{x} {y}' for x,y in pts)
    x0=y0=0;x1=y1=r-1;last=r
    for i,line in enumerate((R/'additions'/f'{r}.txt').read_text().splitlines(),1):
        n,x,y=map(int,line.split());x0=min(x0,x);x1=max(x1,x);y0=min(y0,y);y1=max(y1,y)
        need(last<=n==1+max(x1-x0,y1-y0),line);last=n;pts.append((x,y));changes[n]=len(pts)
    full[r]=pts;need(len(pts)==len(set(pts)),r)
    if not sample_only:check(pts);print('Checked',r,len(pts),flush=True)
for row in rows:
    n,k,b,r,dx,dy,i=[int(row[x]) for x in ('n','points','snapshot','parent','dx','dy','prefix')]
    if sample_only and n!=2027:continue
    sample[n]=(b,k);pts={(x+dx,y+dy) for x,y in full[r][:k]}
    need(len(pts)==k and all(0<=min(t)<=max(t)<n for t in pts) and k-b==int(row['gain']),n)
    if sample_only:check(pts)
    file=W/row['file'];file.write_bytes(encode(n,pts).encode('ascii'));need(parse(file,n)==pts,n)
if sample_only:print('PASS: 3435 points in 2027');sys.exit()
(W/'search-input.txt').write_text('\n'.join(inputs)+'\n')
cat=json.loads(source('catalogue.json','cacbbdf0eb2249937d1eb6534e30e5c09fe0927bfdf0e4bb38b5ae6feb161cd4').read_bytes())
steps={n:k for n,k,*_ in cat['lookup']};M=1000000
sieve=bytearray([1])*(M//2+1)
for j in range(2,math.isqrt(len(sieve))+1):
    if sieve[j]:sieve[j*j::j]=bytes(len(sieve[j*j::j]))
pr=[p for p in range(3,len(sieve)) if sieve[p]];idx=0;last=auto=top=cnt=small=di=au=both=0;crop={}
for prev,p in zip(pr,pr[1:]):
    h=p//2;D=2*p-2*prev-1;impact=set()
    for j in range(p-1,max(-1,p-1-D),-1):
        if j+1<p:impact.add(j+1)
        x=(j-h)%p
        if x:impact.add(pow(x,-1,p))
    lose=[0]*(D+1)
    for y in impact:
        a=(pow(y,-1,p)+h)%p;b=y-1;outer=a if a<h else a+p
        for X,Y in ((a,b if b<h else b+p),(a+p,b if b<h else b+p),(outer,b+p if b<h else b)):
            d=2*p-max(X,Y)
            if 1<=d<=D:lose[d]+=1
    left=3*(p-1)
    for d in range(1,D+1):left-=lose[d];crop[2*p-d]=left

start=None;intervals=[]
for n in range(1,M+1):
    last=steps.get(n,last)
    if idx<len(pr) and n==2*pr[idx]:auto=3*(pr[idx]-1);idx+=1
    b=max(last,auto);top=max(top,changes.get(n,0));a=max(b,crop.get(n,0));w=max(a,top)
    if n in sample:need(sample[n]==(b,w),n)
    cnt+=w>b;small+=n<=64000 and w>b;di+=top>b;au+=a>b;both+=top>b and a>b
    if w>b and start is None:start=n
    if w==b and start is not None:intervals.append((start,n-1));start=None
if start is not None:intervals.append((start,M))
need(intervals==[tuple(map(int,row[:2])) for row in list(csv.reader((R/'intervals.csv').open()))[1:]],'intervals')
need((cnt,small,di,au,both)==(366010,10346,3140,362906,36),'counts')
print('PASS: 7 extensions, 10 RLE exports, 366010 improved sizes; 10346 through 64000')
