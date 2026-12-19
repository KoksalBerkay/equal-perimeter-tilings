#!/usr/bin/env python3
"""Exact replay of equal-perimeter tilings, exclusion, and affine cover."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from math import lcm

# Coordinates [x0, x1, y0, y1]. Nandakumar's p. 4 layout rescaled by 2.
SEVEN = [(0,31,0,8),(31,43,0,27),(43,48,0,34),(0,11,8,36),
         (11,31,8,27),(11,43,27,34),(11,48,34,36)]
# Jandhyala's 84-square coordinate data:
# https://raw.githubusercontent.com/jvvk/mathematics/main/equal-perimeter-rectangles/verify/noncongruent_9.json
NINE = [(0,10,12,67),(0,48,67,84),(0,53,0,12),(10,48,40,67),
        (10,53,12,34),(10,69,34,40),(48,69,40,84),(53,84,0,34),(69,84,34,84)]

def step(H,c,r):
    return H-1-c+r, 2-H+c-2*r

def strip(H,k,append=False,check=False):
    H=F(H)
    def end(c):
        r=H-2*c
        for _ in range(k):
            c,r=step(H,c,r)
        return 5-4*H+5*c-3*r
    e0,e1=end(F(0)),end(F(1))
    c=-e0/(e1-e0)
    r=H-2*c
    x=1-H+c
    tiles=[(0,1-c,0,c),(0,x,c,H)]
    bottom=True
    def add(a,b,l,h):
        tiles.append((a,b,l,h) if bottom else (a,b,H-h,H-l))
    for _ in range(k):
        newc,newr=step(H,c,r)
        if check:
            assert 0<r<1 and 0<newc<H and newr>0
        add(x,x+r,c,c+1-r)
        add(x,x+1-newc,c+1-r,H)
        x+=r
        c,r=newc,newr
        bottom=not bottom
    u=1-H+c
    K=r-2*u
    f=1-H+K
    if check:
        assert 0<u<r and 0<r-u<1 and K>0 and f>0
    add(x,x+u,c,H)
    add(x+u,x+r,c,c+1-(r-u))
    add(x+u,x+u+1-K,c+1-(r-u),H)
    add(x+r,x+r+f,0,H-K)
    W=x+r+f
    assert x+u+1-K==W
    if append:
        assert H==F(4,5)
        tiles.append((W,W+1-H,0,H))
        W+=1-H
    return W,tiles

def widths(tiles):
    return [b-a for a,b,_,_ in tiles]
def validate(W,H,tiles,D=1,distinct=True):
    assert all(0<=a<b<=W and 0<=c<d<=H and b-a+d-c==D for a,b,c,d in tiles)
    if distinct:
        assert len({min(b-a,d-c) for a,b,c,d in tiles})==len(tiles)
    assert sum((b-a)*(d-c) for a,b,c,d in tiles)==W*H
    assert all(max(a,p)>=min(b,q) or max(c,r)>=min(d,s)
               for (a,b,c,d),(p,q,r,s) in combinations(tiles,2))

def rref(rows):
    a=[[F(x) for x in row] for row in rows]
    n=len(a[0])-1
    piv=[]
    for j in range(n):
        pos=next((k for k in range(len(piv),len(a)) if a[k][j]),None)
        if pos is None:
            continue
        i=len(piv)
        a[pos],a[i]=a[i],a[pos]
        u=a[i][j]
        a[i]=[x/u for x in a[i]]
        for k,row in enumerate(a):
            if k!=i and row[j]:
                f=row[j]
                a[k]=[x-f*y for x,y in zip(row,a[i])]
        piv.append(j)
    return list(zip(piv,a)), any(row[-1] for row in a[len(piv):])

def forms(w,h,pattern):
    def form(coords):
        arr=[0]*(w+h)
        for col,sign in coords:
            if col>=0:
                arr[col]+=sign
        return arr
    xs=[form(((i-1,1),(i-2,-1))) for i in range(1,w+1)]
    # Gap i=1 begins at coordinate zero, also for the vertical axis.
    ys=[form(((w+i-1,1),(w+i-2 if i>1 else -1,-1))) for i in range(1,h+1)]
    ww=[form(((b-1,1),(a-1,-1))) for a,b,c,d in pattern]
    hh=[form(((w+d-1,1),(w+c-1 if c else -1,-1))) for a,b,c,d in pattern]
    return ww,hh,xs+ys

def rank(tiles):
    xs=sorted({x for a,b,c,d in tiles for x in (a,b)})
    ys=sorted({y for a,b,c,d in tiles for y in (c,d)})
    return len(xs)-1,len(ys)-1,[(xs.index(a),xs.index(b),ys.index(c),ys.index(d))
                                for a,b,c,d in tiles]

def rank_family(template,H,with_positions=False):
    w,h,pat=rank(template)
    ww,hh,_=forms(w,h,pat)
    rows=[[x+y for x,y in zip(a,b)]+[1] for a,b in zip(ww,hh)]
    rows.append([0]*(w+h-1)+[1,H])
    a,bad=rref(rows)
    assert not bad and len(a)==w+h
    p=[row[-1] for _,row in a]
    X=[F(0)]+p[:w]
    Y=[F(0)]+p[w:]
    tiles=[(X[a],X[b],Y[c],Y[d]) for a,b,c,d in pat]
    if with_positions:
        return X,Y
    return X[-1],tiles

def patterns(w,h,n):
    full=(1<<(w*h))-1
    def go(mask,acc):
        if mask==full:
            if len(acc)==n and len({a for a,_,_,_ in acc}|{b for _,b,_,_ in acc})==w+1 and len({c for _,_,c,_ in acc}|{d for _,_,_,d in acc})==h+1:
                yield tuple(acc)
            return
        if len(acc)==n or w*h-mask.bit_count()<n-len(acc):
            return
        empty=full^mask
        j=(empty&-empty).bit_length()-1
        x,y=j%w,j//w
        for b in range(x+1,w+1):
            row=((1<<(b-x))-1)<<j
            new=0
            for d in range(y+1,h+1):
                bits=row<<((d-y-1)*w)
                if mask&bits:
                    break
                new|=bits
                yield from go(mask|new,acc+[(x,b,y,d)])
    yield from go(0,[])

def obstruction(w,h,pat):
    ww,hh,gg=forms(w,h,pat)
    rows=[[x+y for x,y in zip(a,b)]+[1] for a,b in zip(ww,hh)]
    rr,bad=rref(rows)
    if bad:
        return 0
    def constant(f):
        f=list(map(F,f))+[F(0)]
        for col,row in rr:
            u=f[col]
            f=[x-u*y for x,y in zip(f,row)]
        return None if any(f[:-1]) else -f[-1]
    if any((v:=constant(g)) is not None and v<=0 for g in gg):
        return 1
    if any(constant([x-y for x,y in zip(a,b)])==0 for a,b in combinations(ww,2)):
        return 2
    if any(constant([x+y for x,y in zip(a,b)])==1 for a,b in combinations(ww,2)):
        return 3
    raise AssertionError((w,h,pat))

def exclusion():
    expected=[(0,0,2,0),(0,0,6,0),(0,4,21,0),(0,28,104,0),(4,248,582,0)]
    for n,f in zip(range(2,7),expected):
        counts=Counter(obstruction(w,h,pat) for w in range(1,n+1)
             for h in range(1,n+2-w) if w*h>=n for pat in patterns(w,h,n))
        assert tuple(counts[i] for i in range(4))==f, (n,counts)
        print(f"N={n}: {sum(f)} rank grids, exclusion counts {f}")

def cover():
    ranges=[("7",F(5,6),F(11,9)),("9",F(6,7),F(9,5)),
            (2,F(17,22),F(9,7)),(3,F(29,37),F(5,4)),
            (7,F(196,251),F(34,27)),(8,F(317,406),F(165,131))]
    def model(name,H):
        return rank_family(SEVEN,H) if name=="7" else rank_family(NINE,H) if name=="9" else strip(H,name)
    table=[]
    points={F(1),F(28,5)}
    for name,l,u in ranges:
        A,X=model(name,F(0))
        W1,Y=model(name,F(1))
        B=W1-A
        assert A>0
        # Both coordinate gaps for the rank-layout templates and both
        # dimensions for every strip tile are positive in the open interval.
        if isinstance(name,str):
            inputs=SEVEN if name=="7" else NINE
            pl,pu=rank_family(inputs,l,True),rank_family(inputs,u,True)
            for vl,vu in zip(pl,pu):
                for i in range(len(vl)-1):
                    a,b=vl[i+1]-vl[i],vu[i+1]-vu[i]
                    assert min(a,b)>=0 and max(a,b)>0
        for xl,xu in zip(model(name,l)[1],model(name,u)[1]):
            for i in (0,2):
                a,b=xl[i+1]-xl[i],xu[i+1]-xu[i]
                assert min(a,b)>=0 and max(a,b)>0
        bad=set()
        for i,j in combinations(range(len(X)),2):
            a,c=widths(X)[i],widths(X)[j]
            b,d=widths(Y)[i]-a,widths(Y)[j]-c
            for f,g in ((a-c,b-d),(a+c-1,b+d)):
                assert f or g
                if g and l<(-f/g)<u:
                    bad.add(-A*g/f+B)
        pts={A/l+B,A/u+B}|bad
        points|={x for x in pts if 1<=x<=F(28,5)}
        table.append((name,A,B,l,u,bad))
    points=sorted(points)
    tests=sorted(set(points)|{(a+b)/2 for a,b in zip(points,points[1:])})
    for rho in tests:
        for name,A,B,l,u,bad in table:
            if rho==B:
                continue
            H=A/(rho-B)
            if l<H<u and rho not in bad:
                W,tiles=model(name,H)
                assert W/H==rho
                validate(W,H,tiles)
                break
        else:
            raise AssertionError(rho)
    for name,A,B,l,u,bad in table:
        print(f"Template {name!r}: W={A}+({B})H; {len(bad)} degeneracies")
    print(f"Continuous low-ratio cover: {len(tests)} point/midpoint checks")

def main():
    exclusion()
    cover()
    validate(48,36,SEVEN,39)
    validate(51,36,SEVEN+[(48,51,0,36)],39)
    validate(84,84,NINE,65)
    windows=[F(119,100),F(6,5),F(31,25),F(4,5)]
    for H in windows:
        for k in range(2 if H in (F(6,5),F(4,5)) else 8,81):
            W,tiles=strip(H,k,H==F(4,5),check=True)
            assert len(tiles)==2*k+6+(H==F(4,5))
            validate(W,H,tiles)
    print("304 exact strip instances")
    for H in (F(6,5),F(4,5)):
        for k in range(2,8):
            W,tiles=strip(H,k,H==F(4,5))
            D=lcm(W.denominator,H.denominator,*(F(x).denominator for t in tiles for x in t))
            print(k,H,W*D,H*D,D)

if __name__=="__main__":
    main()
