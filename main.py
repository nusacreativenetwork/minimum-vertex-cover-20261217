import os
import sys
from functools import lru_cache


def _components(adj, verts):
    seen = 0
    comps = []
    rest = verts
    while rest:
        lsb = rest & -rest
        stack = [lsb.bit_length() - 1]
        seen |= lsb
        comp = 0
        while stack:
            v = stack.pop()
            comp |= 1 << v
            nb = adj[v] & verts & ~seen
            while nb:
                b = nb & -nb
                seen |= b
                stack.append(b.bit_length() - 1)
                nb ^= b
        comps.append(comp)
        rest &= ~comp
    return comps


def _bipartite_cover(adj, verts):
    """Exact MVC size via Koenig (max matching) if bipartite, else None."""
    color = {}
    match_to = {}
    # BFS 2-coloring per component, collecting left side.
    left = []
    rest = verts
    while rest:
        start = (rest & -rest).bit_length() - 1
        color[start] = 0
        queue = [start]
        rest &= ~(1 << start)
        while queue:
            v = queue.pop()
            if color[v] == 0:
                left.append(v)
            nb = adj[v] & verts
            while nb:
                b = nb & -nb
                u = b.bit_length() - 1
                nb ^= b
                if u in color:
                    if color[u] == color[v]:
                        return None
                else:
                    color[u] = color[v] ^ 1
                    rest &= ~b
                    queue.append(u)
    # Kuhn augmenting paths (components here are small).
    sys.setrecursionlimit(10000)

    def try_k(u, seen):
        nb = adj[u] & verts
        while nb:
            b = nb & -nb
            v = b.bit_length() - 1
            nb ^= b
            if v in seen:
                continue
            seen.add(v)
            if v not in match_to or try_k(match_to[v], seen):
                match_to[v] = u
                return True
        return False

    matching = 0
    for u in left:
        if try_k(u, set()):
            matching += 1
    return matching


def _solve_component(adj, verts):
    # Drop isolated vertices.
    live = 0
    m = verts
    while m:
        b = m & -m
        v = b.bit_length() - 1
        if adj[v] & verts:
            live |= b
        m ^= b
    verts = live
    if not verts:
        return 0
    bip = _bipartite_cover(adj, verts)
    if bip is not None:
        return bip

    adj_t = tuple(adj)

    @lru_cache(maxsize=None)
    def rec(mask):
        # Leaf reduction: a degree-1 vertex's neighbour is in some optimum.
        total = 0
        while True:
            # Drop isolated vertices.
            live = 0
            mm0 = mask
            while mm0:
                b0 = mm0 & -mm0
                if adj_t[b0.bit_length() - 1] & mask:
                    live |= b0
                mm0 ^= b0
            mask = live
            if not mask:
                return total
            # Find a leaf and a max-degree vertex in one scan.
            leaf_nb = -1
            best_v, best_d = -1, -1
            mm = mask
            while mm:
                b = mm & -mm
                v = b.bit_length() - 1
                mm ^= b
                d = (adj_t[v] & mask).bit_count()
                if d == 1:
                    leaf_nb = (adj_t[v] & mask).bit_length() - 1
                    break
                if d > best_d:
                    best_d, best_v = d, v
            if leaf_nb >= 0:
                total += 1
                mask &= ~(1 << leaf_nb)
                continue
            break
        if not mask:
            return total
        # Lower bound: greedy maximal matching.
        used = 0
        lb = 0
        mm = mask
        while mm:
            b = mm & -mm
            v = b.bit_length() - 1
            mm ^= b
            if used & b:
                continue
            nb = adj_t[v] & mask & ~used
            if nb:
                used |= b | (nb & -nb)
                lb += 1
        # Upper bound: greedy cover by max degree (cheap approximation here:
        # take best_v repeatedly is costly; use matching endpoints = 2*lb).
        # Branch on max-degree vertex: take it, or take all its neighbours.
        v = best_v
        nb = adj_t[v] & mask
        take_v = 1 + rec(mask & ~(1 << v))
        if total + lb >= take_v:
            return total + take_v
        take_nb = nb.bit_count() + rec(mask & ~nb & ~(1 << v))
        return total + (take_v if take_v < take_nb else take_nb)

    return rec(verts)


def mvc_size(n, edges):
    adj = [0] * n
    for u, v in edges:
        if u != v:
            adj[u] |= 1 << v
            adj[v] |= 1 << u
    verts = (1 << n) - 1 if n else 0
    return sum(_solve_component(adj, c) for c in _components(adj, verts))


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 1
    out = []
    for _ in range(nums[0]):
        n, m = nums[pos], nums[pos + 1]
        pos += 2
        edges = []
        for _ in range(m):
            edges.append((nums[pos], nums[pos + 1]))
            pos += 2
        out.append(str(mvc_size(n, edges)))
    return "\n".join(out) + "\n"


def main():
    try:
        names = [f for f in os.listdir("/input") if f.endswith(".in")]
    except OSError:
        names = []
    if names:
        os.makedirs("/output", exist_ok=True)
        for name in names:
            with open(os.path.join("/input", name), "rb") as fh:
                result = solve(fh.read())
            with open(os.path.join("/output", name[:-3] + ".out"), "w") as fh:
                fh.write(result)
    else:
        sys.stdout.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
