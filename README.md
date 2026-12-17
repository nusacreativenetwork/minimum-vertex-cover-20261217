# Minimum Vertex Cover — Fast Exact Graph Kernel

Entry for the make.fun bounty "Minimum Vertex Cover: Fast Exact Graph
Kernel" (free entry, $2 pot, top 3 paid).

`main.py` (Python standard library only) reads up to 64 undirected graphs
(N <= 40) from `/input/<id>.in` (or stdin) and writes each exact minimum
vertex cover size to `/output/<id>.out` (or stdout).

Method: component split, isolated-vertex and leaf reductions, Koenig's
theorem (maximum matching) for bipartite components, and bitmask
branch-and-bound (branch on a max-degree vertex: take it or all its
neighbours; maximal-matching lower bound; memoised masks) for the rest.
Verified on all public kit examples and against brute force on 500 random
small graphs.
