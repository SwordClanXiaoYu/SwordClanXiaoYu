from matrix import sample, water, fish, FPS, timeline
from fit import optimize, graph, energy
from statistics import median
from time import perf_counter

def scenes(grid):
    previous=next(f for i,(f,*_) in enumerate(timeline(grid)) if i==int(8.5*FPS)-1)
    return [(grid,water(grid,0)),(previous,fish(grid,0)),(fish(grid,8*FPS-1),grid)]

if __name__=="__main__":
    for method in ("cyclic","heap","scan"):
        times=[]
        pairs=scenes(sample())
        for _ in range(7):
            start=perf_counter()
            runs=[optimize(a,b,method) for a,b in pairs]
            times.append(1000*(perf_counter()-start))
        ratios=[trace[len(trace)//2-1][2]/energy(a,b,graph(a))
                for (a,b),trace in zip(pairs,runs)]
        print(method,round(median(times),2),"ms", [len(t) for t in runs], "halfway residual", [round(r,4) for r in ratios])

