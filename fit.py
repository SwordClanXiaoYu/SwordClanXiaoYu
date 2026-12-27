"""Discrete coordinate descent on a four-neighbour error graph."""
import heapq

def graph(grid):
    return {p:tuple(q for q in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)) if q in grid)
            for p in grid for x,y in [p]}

def energy(grid,target,adj):
    e={p:grid[p]-target[p] for p in grid}
    return sum(5*v*v+sum((v-e[q])**2 for q in adj[p] if p<q) for p,v in e.items())

def optimize(grid,target,method="heap"):
    """Return (pixel, new value, remaining energy) for each accepted step.
    Restrict each move to one level toward the target. Even at the largest
    absolute residual the best available gain is >= 10 - (5+4) > 0.
    """
    adj=graph(grid)
    error={p:grid[p]-target[p] for p in grid}
    loss=energy(grid,target,adj)
    trace=[]
    version=dict.fromkeys(grid,0)
    queue=[]
    def gain(p):
        e=error[p]
        if not e:
            return 0
        return (2*abs(e)-1)*(5+len(adj[p])) - (2 if e>0 else -2)*sum(error[q] for q in adj[p])
    def update(p):
        version[p]+=1
        if error[p]:
            heapq.heappush(queue,(-gain(p),p,version[p]))
    def step(p,g):
        nonlocal loss
        error[p]+=1 if error[p]<0 else -1
        loss-=g
        trace.append((p,target[p]+error[p],loss))
    if method=="heap":
        for p in grid:
            update(p)
        while queue:
            neg,p,v=heapq.heappop(queue)
            if version[p]==v:
                step(p,-neg)
                update(p)
                for q in adj[p]:
                    update(q)
    elif method=="scan":
        while loss:
            neg,p=min((-gain(p),p) for p in grid)
            step(p,-neg)
    elif method=="cyclic":
        while loss:
            for p in grid:
                g=gain(p)
                if g>0:
                    step(p,g)
    else:
        raise ValueError(method)
    if loss or any(error.values()):
        raise ArithmeticError("Incomplete fit")
    return trace
