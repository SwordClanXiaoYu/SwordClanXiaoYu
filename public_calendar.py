"""Read the public contribution grid without authentication or cookies."""
import datetime as dt
import re
import urllib.request

def snapshot(owner):
    if not re.fullmatch(r'[A-Za-z0-9-]+',owner):
        raise ValueError("Invalid account name")
    url=f'https://github.com/users/{owner}/contributions'
    req=urllib.request.Request(url,headers={'Accept-Language':'en-US'})
    with urllib.request.urlopen(req,timeout=20) as response:
        page=response.read().decode()
    tips=dict(re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>\s*(No|[0-9,]+) contribution',page))
    rows=[]
    for cell in re.findall(r'<td[^>]*data-date="[^"]+"[^>]*>',page):
        attrs=dict(re.findall(r'([\w-]+)="([^"]*)"',cell))
        date=dt.date.fromisoformat(attrs['data-date'])
        level=int(attrs['data-level'])
        count=int(tips[attrs['id']].replace('No','0').replace(',',''))
        if not (0<=level<=4 and bool(level)==bool(count)):
            raise ValueError("Inconsistent day")
        rows.append((date,level,count))
    rows.sort()
    if len(rows) not in (365,366) or any((b[0]-a[0]).days!=1 for a,b in zip(rows,rows[1:])):
        raise ValueError("Incomplete snapshot")
    grid={}
    days=[None]*371
    offset=rows[0][0]-dt.timedelta(days=(rows[0][0].weekday()+1)%7)
    for d,l,n in rows:
        x,y=divmod((d-offset).days,7)
        if x>=53:
            raise ValueError("Calendar exceeds 53 weeks")
        grid[x,y]=l
        days[y*53+x]=(str(d),n)
    print("Verified",len(rows),"dates",rows[0][0],rows[-1][0])
    return grid,days
