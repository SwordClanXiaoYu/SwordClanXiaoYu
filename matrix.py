"""Ripple: an offline pixel short. Run python matrix.py to rebuild both themes."""
from math import sin
import xml.etree.ElementTree as ET
from pathlib import Path
from fit import optimize

PALETTES = {
    "light": "eff1f3 aceebb 4ac26b 2da44e 116329".split(),
    "dark": "151b23 033a16 196c2e 2ea043 56d364".split()
}
def render(paths,width,theme,seconds,static=False):
    palette = PALETTES[theme]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg",viewBox=f"0 0 {width*13} 91",
                     width=str(width*13),height="91")
    for path in paths:
        if path[0][1:] != path[-1][1:] or not all(a[0]<b[0] for a,b in zip(path,path[1:])):
            raise ValueError("Broken loop")
        attrs = dict(x=[str(round(x*13+1.5,2)) for _,x,_,_,_ in path],
                     y=[str(round(y*13+1.5,2)) for _,_,y,_,_ in path],
                     fill=["#"+palette[c] for _,_,_,c,_ in path],
                     opacity=[str(o) for *_,o in path])
        rect = ET.SubElement(svg,"rect",width="10",height="10",rx="2",**{k:v[0] for k,v in attrs.items()})
        for key, values in attrs.items():
            if static or len(set(values))==1:
                continue
            ids=[i for i,v in enumerate(values) if i in (0,len(values)-1) or v!=values[i-1] or v!=values[i+1]]
            ET.SubElement(rect,"animate",calcMode="discrete",attributeName=key,dur=f"{seconds}s",repeatCount="indefinite",
                keyTimes=";".join(str(round(path[i][0]/path[-1][0],6)) for i in ids),
                values=";".join(values[i] for i in ids))
    raw=ET.tostring(svg)
    ET.fromstring(raw)
    if len(raw)>500000 or len(svg)<364:
        raise ValueError("Unexpected image size")
    return raw

FPS=24
INK=(0,2,3,4)
HEAD=(".......",
      "..223..",
      ".33333.",
      "3233.33",
      ".123332",
      "..121..",
      ".......")
TAIL=(("...","3..","23.",".23","23.","3..","..."),
      ("...",".2.",".33","..2",".2.","...","..."),
      ("...","...","..2","..3","..2","...","..."),
      ("...","...",".2.","..2",".33",".2.","..."))

def lagoon(grid,frame,pos):
    """A pearl rises, touches the nose, then lights the reeds in its wake."""
    from math import sin
    t=frame/FPS
    w=max(x for x,y in grid)+1
    out=dict.fromkeys(grid,0)
    def dot(x,y,k=1):
        x=round(x)%w
        y=round(y)
        if (x,y) in grid and 0<=(x-round(pos))%w<10:
            return
        if (x,y) in grid:
            out[x,y]=max(out[x,y],INK[k])
    # Quiet surface glints, and broken sand rather than a full border.
    for x in (3,16,36,49):
        a=x+round(1.2*sin(1.9*t+x))
        dot(a,0)
        dot(a+1,0)
        if sin(t*2+x)>.15:
            dot(a+2,0)
    for x in (0,1,9,12,13,20,23,31,32,39,48,51):
        dot(x,6)
    for x,height in ((5,3),(17,2),(37,2),(45,3)):
        age=pos-(x if x>=35 else x+w)
        sway=round(.72*sin(t*2.5+x))
        if 0<age<4:
            sway=1
        dot(x-1,6)
        dot(x+1,6)
        dot(x-2,5)
        dot(x+2,5)
        for j in range(height):
            dot(x+(sway if j==height-1 else 0),6-j)
        if age>0:
            dot(x+sway,7-height,3 if age<4 else 2)
            dot(x+2,5,2)
            if age<7:
                dot(x+sway+round(sin(age)),6-height-round(age*.38),2)
    # A single white-green pearl detaches from the rightmost reed.
    if t<2.1:
        dot(45,4-min(1,t*1.1),3)
        if .38<t<.7 or 1.38<t<1.68:
            for dx,dy in ((-1,0),(1,0),(0,1),(0,-1)):
                dot(45+dx,3+dy)
    if 2.1<=t<3.0:
        r=(t-2.1)*8
        for dy in range(-3,4):
            if r>=abs(dy):
                dx=(r*r-dy*dy)**.5
                dot(45+dx,3+dy,2 if r<3 else 1)
                dot(45-dx,3+dy)
    if 2.2<t<6.5:
        # Light shed by the tail falls toward the bottom.
        for j in range(4):
            d=(t*1.4+j*.25)%1
            dot(pos-2-10*d,3+3*d+sin(6*d+j),2 if d<.4 else 1)
    if 6.25<t<6.98:
        dot(round(pos)+11+4*(t-6.25),4-2*(t-6.25),3)
    if 6.98<=t<8.5:
        # The last bubble opens into a tiny heart.
        for j,row in enumerate((".#.#.","#####",".###.","..#..")):
            for i,c in enumerate(row):
                if c=="#" and t>6.98+.038*(3-j+abs(i-2)):
                    dot(35+i,1+j,3 if t<7.55 else 2)
    return out

def fish(grid,frame):
    width=max(x for x,y in grid)+1
    # Ease into the pearl, hesitate, then swim home across the seam.
    t=frame/FPS
    if t<2.1:
        u=t/2.1
        pos=23+12*u*u*(3-2*u)
    elif t<2.46:
        pos=35
    else:
        u=min(1,(t-2.46)/4.74)
        ramp=.15
        travel=(u*u/(2*ramp) if u<ramp else
                1-ramp-(1-u)**2/(2*ramp) if u>1-ramp else u-ramp/2)
        pos=35+(width-12)*travel/(1-ramp)
    if t>=8:
        pos=23+4*ease((t-8)/3)-4*ease((t-11)/1.7)+53*ease((t-14)/6)
    x0=int(pos)
    mix=pos-x0
    phase=(frame//3)%8
    tail=TAIL[(0,1,2,3,0,3,2,1)[phase]]
    body=list(HEAD)
    if phase in (1,2,3):
        body[5]=".211..."
    if frame in range(51,55) or frame in range(173,176):
        body[3]="3233233"
    art={}
    for y,row in enumerate(body):
        for x,c in enumerate(tail[y]+row):
            if c!=".":
                art[x,y]=int(c)
    for j in range(3):
        age=(frame+7*j)%24
        if age<13:
            art[-2-j*3,3+((j+1)%3-1)*int(age>5)]=1+(age<4)
    out=lagoon(grid,frame,pos)
    # Filter moving contours at subpixel positions, then requantize.
    for x,y in art.keys() | {(x+1,y) for x,y in art}:
        p=((x0+x)%width,y)
        if p in grid:
            v=(1-mix)*art.get((x,y),0)+mix*art.get((x-1,y),0)
            out[p]=max(out[p],INK[int(v+.5)])
    # Keep the pupil crisp while the outline moves between columns.
    for y in (3,):
        eye=((round(pos)+7)%width,y)
        if eye in grid and body[y][4]==".":
            out[eye]=0
    reunion(out,t,pos)
    return out

def water(grid,t):
    from math import floor
    def lattice(x,y,z):
        h=(x*374761393 ^ y*668265263 ^ z*1442695041)&0xffffffff
        h=((h^(h>>13))*1274126177)&0xffffffff
        return (h^(h>>16))/2**32
    def field(x,y,z):
        a,b,c=map(floor,(x,y,z))
        u,v,w=(d*d*(3-2*d) for d in (x-a,y-b,z-c))
        return sum(lattice(a+i,b+j,c+k)*wx*wy*wz
                   for i,wx in enumerate((1-u,u))
                   for j,wy in enumerate((1-v,v))
                   for k,wz in enumerate((1-w,w)))
    out={}
    for x,y in grid:
        n=.68*field(x*.29+t*.22,y*.34-t*.13,t*.83)+.32*field(x*.64-t*.26,y*.68+t*.19,11+t*1.05)
        out[x,y]=round(3*min(1,max(0,(n-.29)*2.05)))
    return out

def ease(u):
    u=max(0,min(1,u))
    return u*u*(3-2*u)

def reunion(out,t,pos):
    """The heart hatches. A little scout fetches two friends from the reeds."""
    def dot(x,y,v):
        x=round(x)%53
        if (x-round(pos))%53>=10 and 0<=y<7:
            out[x,y]=INK[v]
    def fry(x,y,left=False):
        # The two-pixel fork folds on alternating strokes.
        sign=1 if left else -1
        for j in (-1,0,1):
            dot(x,y+j,2 if j else 3)
            dot(x+sign,y+j,3 if j==0 else 2)
        dot(x-sign,y,3)
        dot(x+2*sign,y,1)
        for j in (-1,1):
            dot(x+3*sign,y+(j if int(6*t)%2 else 0),2)
    if t<8.5:
        return
    a=t-8.5
    if a<.55:
        for dx,dy in ((0,1),(0,-1),(2,0),(-2,0)):
            dot(37+dx*(1+2*a),round(3+dy*(1+3*a)),2)
    # The scout darts to the right, across the seam, then turns to greet the adult.
    x=37+31*ease(a/4.2)
    if a<4.4:
        fry(x,3+round(sin(a*3)))
        for j in range(2):
            if a>2.35+j*.68:
                fry(x-7*(1+j),2+2*j)
    else:
        # A call and response, then everyone follows in formation.
        u=ease((a-4.4)/1.85)
        for j in range(3):
            xx=15-7*j+u*(pos-23+1)
            fry(xx,3+round(sin(3*a+j)),a<5.25)
        if a<6.25:
            for j in range(3):
                k=(a-4.4)*2-j
                if 0<k<1.5:
                    dot(18-7*j+round(k),4-round(3*k),3)
    return

def blend(first,last):
    """Use the priority queue solver to order all intermediate pixel changes."""
    changes=optimize(first,last)
    state=first.copy()
    cursor=0
    for i in range(FPS):
        end=round(len(changes)*ease((i+1)/FPS))
        while cursor<end:
            p,value,_=changes[cursor]
            state[p]=value
            cursor+=1
        yield state.copy()

GRID=tuple((x,y) for x in range(53) for y in range(7))
LAP=20
def sequence():
    # Noise is sampled on a continuous time axis across the repeat boundary.
    for i in range(8*FPS):
        yield water(GRID,(i-8*FPS)/FPS)
    rows=Path(__file__).with_name('letters.txt').read_text().splitlines()
    if len(rows)!=156:
        raise ValueError("Missing title frames")
    for row in rows:
        title={(x,y):int(row[53*y+x]) for x,y in GRID}
        yield title
    yield from blend(title,fish(GRID,0))
    for i in range(LAP*FPS):
        scene=fish(GRID,i)
        yield scene
    yield from blend(scene,water(GRID,-11))
    for i in range(3*FPS):
        yield water(GRID,-11+i/FPS)

def build(folder):
    frames=list(sequence())
    seconds=len(frames)/FPS
    frames.append(frames[0])
    paths=[]
    still=[]
    portrait=fish(GRID,184)
    for p in GRID:
        x,y=p
        paths.append([(i/FPS,x,y,f[p],1) for i,f in enumerate(frames)
                      if i in (0,len(frames)-1) or f[p]!=frames[i-1][p]])
        still.append([(i,x,y,portrait[p],1) for i in (0,1)])
    files={}
    for theme in PALETTES:
        files[f"matrix-{theme}.svg"]=render(paths,53,theme,seconds)
        files[f"static-{theme}.svg"]=render(still,53,theme,seconds,True)
    for name,raw in files.items():
        (folder/name).write_bytes(raw)
    return files

if __name__=="__main__":
    build(Path(__file__).parent/"assets")
