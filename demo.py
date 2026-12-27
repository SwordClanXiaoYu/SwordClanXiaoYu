"""Build a standalone interactive demo with no network dependencies."""
from matrix import GRID, fish, PALETTES, FONT, FPS
from pathlib import Path
import json
grid=GRID
def encode(frame):
    return ''.join(str(frame[x,y]) for y in range(7) for x in range(53))
data=dict(font=FONT,fish=[encode(fish(grid,i)) for i in range(20*FPS)],
          colors=PALETTES)
html=Path('pond.html.in').read_text(encoding='utf8')
Path('../pond.html').write_text(html.replace('/*DATA*/',json.dumps(data)),encoding='utf8')
