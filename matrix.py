import datetime as dt
import json
import os
import random
import tomllib
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

PALETTES = {
    "light": "eff1f3 aceebb 4ac26b 2da44e 116329".split(),
    "dark": "151b23 033a16 196c2e 2ea043 56d364".split()
}
LEVELS = "NONE FIRST_QUARTILE SECOND_QUARTILE THIRD_QUARTILE FOURTH_QUARTILE".split()

def calendar():
    query = """query($user:String!){user(login:$user){contributionsCollection{
      contributionCalendar{weeks{contributionDays{date weekday contributionLevel}}}}}}"""
    body = json.dumps(dict(query=query, variables=dict(user=os.environ["GITHUB_REPOSITORY_OWNER"])))
    req = urllib.request.Request("https://api.github.com/graphql", body.encode(),
        {"Authorization":"Bearer "+os.environ["GH_TOKEN"], "Content-Type":"application/json"})
    with urllib.request.urlopen(req, timeout=25) as response:
        data = json.load(response)
    if data.get("errors"):
        raise ValueError("Contribution query failed")
    weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    grid = {}
    dates = []
    for x, week in enumerate(weeks):
        for day in week["contributionDays"]:
            date = dt.date.fromisoformat(day["date"])
            y = day["weekday"]
            if (date.weekday()+1)%7 != y or (x,y) in grid:
                raise ValueError("Invalid weekday")
            dates.append(date)
            grid[x,y] = LEVELS.index(day["contributionLevel"])
    if not (52 <= len(weeks) <= 54 and 364 <= len(grid) <= 367 and
            all((b-a).days == 1 for a,b in zip(dates,dates[1:]))):
        raise ValueError("Incomplete calendar")
    return grid

def sample():
    rng = random.Random(19)
    return {(x,y):rng.choices(range(5),[60,14,11,9,6])[0]
            for x in range(53) for y in range(7)}

def wave(grid):
    for (x,y),level in grid.items():
        t = 4+x*.34+abs(3-y)*.22
        yield [(s,x,y,c,1) for s,c in [(0,level),(t,level),(t+.65,min(4,level+2)),(t+2,level),(30,level)]]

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

from fit import optimize, energy, graph

FPS=24
INK=(0,2,3,4)
FONT=tuple(".".join(row) for row in zip(
    ("....","3333","3...","333.","3...","3...","...."),
    (".","3",".","3","3","3","."),
    ("....","....","3333","33..","..33","333.","...."),
    ("....","3..3","3..3","3333","3..3","3..3","....")))

def title(grid):
    return {(x,y):INK[int(FONT[y][x-18])] if 18<=x<18+len(FONT[y]) and
            FONT[y][x-18]!='.' else 0 for x,y in grid}

# Four indexed inks. A high forehead, two-pixel pupil and pale cheek.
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
    if t>=6.98:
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

def timeline(grid):
    current=grid.copy()
    def hold(seconds,name):
        for _ in range(seconds*FPS):
            yield current.copy(),name,0,0
    def fit(target,seconds,name):
        trace=optimize(current,target)
        loss=energy(current,target,graph(grid))
        j=0
        for i in range(1,int(seconds*FPS)+1):
            stop=round(len(trace)*(i-1)/(seconds*FPS-1))
            while j<stop:
                p,v,loss=trace[j]
                current[p]=v
                j+=1
            yield current.copy(),name,j,loss
    yield from fit(water(grid,0),2,"Fit / Water")
    letters=Path(__file__).with_name("letters.txt").read_text().splitlines()
    if len(letters)!=156:
        raise ValueError("Incomplete title sequence")
    for i,row in enumerate(letters):
        current={(x,y):int(row[y*53+x]) if x<53 else 0 for x,y in grid}
        yield current.copy(),"Water" if i<24 else "FisH",0,0
    yield from fit(fish(grid,0),.5,"Fit / Fish")
    for i in range(8*FPS):
        current=fish(grid,i)
        yield current.copy(),"Swim",0,0
    yield from fit(grid,5,"Fit / Calendar")
    yield from hold(16,"Calendar")

def story(grid):
    frames=[a for a,*_ in timeline(grid)]+[grid]
    frames[22*FPS-1]=frames[22*FPS-2]  # First fully restored frame at exactly 22 s.
    for x,y in grid:
        yield [(i/FPS,x,y,f[x,y],1) for i,f in enumerate(frames)
               if i in (0,len(frames)-1) or f[x,y]!=frames[i-1][x,y]]

def build(grid,mode,folder,seconds=38):
    if mode=="rotate":
        mode=("story","wave")[(dt.date.today().toordinal()//7)%2]
    paths=list({"story":story,"wave":wave}[mode](grid))
    width=max(x for x,y in grid)+1
    files={}
    for theme in PALETTES:
        for static in (False,True):
            name=("static" if static else "matrix")+"-"+theme+".svg"
            files[name]=render(paths,width,theme,seconds,static)
    folder.mkdir(exist_ok=True)
    for name,raw in files.items():
        (folder/name).write_bytes(raw)

if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--live",action="store_true")
    args=parser.parse_args()
    config=tomllib.loads(Path("matrix.toml").read_text())
    seconds=config["seconds"]
    if type(seconds)!=int or not 15<=seconds<=120:
        raise ValueError("Expected 15 to 120 seconds")
    build(calendar() if args.live else sample(),config["mode"],Path("assets"),seconds)





