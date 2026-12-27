from matrix import water, fish, FPS, GRID, sequence
from fit import optimize, graph, energy
from statistics import median
from time import perf_counter

def scenes(grid):
    frames=list(sequence())
    return [(frames[347],fish(grid,0)),(fish(grid,479),water(grid,-11))]

if __name__=="__main__":
    for method in ("cyclic","heap","scan"):
        times=[]
        pairs=scenes(GRID)
        for _ in range(7):
            start=perf_counter()
            runs=[optimize(a,b,method) for a,b in pairs]
            times.append(1000*(perf_counter()-start))
        ratios=[trace[len(trace)//2-1][2]/energy(a,b,graph(a))
                for (a,b),trace in zip(pairs,runs)]
        print(method,round(median(times),2),"ms", [len(t) for t in runs], "halfway residual", [round(r,4) for r in ratios])

