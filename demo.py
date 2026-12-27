"""Build a standalone interactive demo with no network dependencies."""
from matrix import sample, fish, PALETTES, FONT, FPS
from pathlib import Path
import json
import sys
grid=sample()
days=None
if len(sys.argv)>1:
    from public_calendar import snapshot
    from matrix import build
    live,days=snapshot(sys.argv[1])
    grid=dict.fromkeys(grid,0)
    grid.update(live)
    build(live,"story",Path("assets"))
def encode(frame):
    return ''.join(str(frame[x,y]) for y in range(7) for x in range(53))
data=dict(days=days,font=FONT,fish=[encode(fish(grid,i)) for i in range(8*FPS)],
          grid=encode(grid),colors=PALETTES)
html=Path('pond.html.in').read_text(encoding='utf8')
Path('../pond.html').write_text(html.replace('/*DATA*/',json.dumps(data)),encoding='utf8')
