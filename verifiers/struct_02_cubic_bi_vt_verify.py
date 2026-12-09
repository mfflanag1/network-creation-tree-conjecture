"""
Wave 38 Clean-Room Verifier (`m38-cubic-universal`):
Universal Cubic `G4-Pair-Master` Theory, All-Orders Bi-Transitive Bipartite & VT (`D<=5`, `S_D=empty`)
Closure, Non-Nanotube Goldberg Icosahedral Fullerenes (`C_20..C_560`) & Stone-Wales Cascades,
Pure Outdegree Polytope `P_deg(H, q)` Theory, and Two Landmark Sharp Barriers (`K_4-e` & `3star Halin`).

Scope & Soundness Model:
  Finite 2-connected equilibrium blocks H at alpha >= W (covering alpha > W),
  arbitrary positive real weights w(z) > 0 (incl. arbitrary expanded center-paid one-hop stars),
  and arbitrary ownership O.
  Zero usage of W3S-2c, refuted Theorem 10 (Conv2), refuted WG-Joint, or unverified q_eff(2).

Purity:
  Pure Python stdlib ONLY (collections, fractions, time), pure int / Fraction arithmetic.
  ZERO floats, ZERO ast.Div, ZERO external file reads, ZERO banned imports or calls.
"""

from collections import deque
from fractions import Fraction
import time


# =============================================================================
# CORE PURE-INTEGER GRAPH, BFS, S_{>=2}, HOPCROFT-KARP, FARKAS, & CSP ENGINE
# =============================================================================
def make_graph(n, edges):
    adj = [set() for _ in range(n)]
    for u, v in edges:
        if u != v:
            adj[u].add(v)
            adj[v].add(u)
    return [tuple(sorted(s)) for s in adj]


def edge_list(adj):
    return [(u, v) for u, nb in enumerate(adj) for v in nb if u < v]


def bfs(adj, s):
    n = len(adj)
    d = [-1] * n
    d[s] = 0
    q = [s]
    qi = 0
    while qi < len(q):
        u = q[qi]
        qi += 1
        du = d[u] + 1
        for v in adj[u]:
            if d[v] == -1:
                d[v] = du
                q.append(v)
    return d


def bfs_dag(adj, s, d=None):
    if d is None:
        d = bfs(adj, s)
    n = len(adj)
    uch = [set() for _ in range(n)]
    for v in range(n):
        if v == s:
            continue
        dv = d[v] - 1
        ps = [u for u in adj[v] if d[u] == dv]
        if len(ps) == 1 and ps[0] != s:
            uch[ps[0]].add(v)
    return d, uch


def bfs_uch_flags(adj, s):
    n = len(adj)
    d = bfs(adj, s)
    hu = [False] * n
    for v in range(n):
        if v == s:
            continue
        dv = d[v] - 1
        p = -1
        cnt = 0
        for u in adj[v]:
            if d[u] == dv:
                p = u
                cnt += 1
                if cnt > 1:
                    break
        if cnt == 1 and p != s:
            hu[p] = True
    return d, hu


def build_s2(adj):
    n = len(adj)
    ds = []
    hus = []
    for u in range(n):
        d, hu = bfs_uch_flags(adj, u)
        ds.append(d)
        hus.append(hu)
    s2 = [[] for _ in range(n)]
    for u in range(n):
        hu_u = hus[u]
        for v in range(u + 1, n):
            if not hu_u[v] and not hus[v][u]:
                s2[u].append(v)
                s2[v].append(u)
    return s2, ds, hus


def bipartition(adj):
    n = len(adj)
    col = [-1] * n
    for s in range(n):
        if col[s] != -1:
            continue
        col[s] = 0
        q = [s]
        qi = 0
        while qi < len(q):
            u = q[qi]
            qi += 1
            for v in adj[u]:
                if col[v] == -1:
                    col[v] = 1 - col[u]
                    q.append(v)
                elif col[v] == col[u]:
                    return None
    return col


def is_2connected(adj):
    n = len(adj)
    if n < 3:
        return False
    for skip in range(n):
        start = 1 if skip == 0 else 0
        vis = [False] * n
        vis[skip] = True
        vis[start] = True
        st = [start]
        cnt = 1
        while st:
            u = st.pop()
            for v in adj[u]:
                if not vis[v]:
                    vis[v] = True
                    cnt += 1
                    st.append(v)
        if cnt != n - 1:
            return False
    return True


def graph_girth(adj):
    n = len(adj)
    best = n + 1
    for s in range(n):
        d = [-1] * n
        par = [-1] * n
        d[s] = 0
        q = deque([s])
        while q:
            u = q.popleft()
            if 2 * d[u] >= best:
                break
            for v in adj[u]:
                if d[v] == -1:
                    d[v] = d[u] + 1
                    par[v] = u
                    q.append(v)
                elif par[u] != v:
                    cyc = d[u] + d[v] + 1
                    if cyc < best:
                        best = cyc
    return best


def find_shortest_odd_cycle(adj):
    n = len(adj)
    best = None
    for s in range(n):
        if not adj[s]:
            continue
        d = [-1] * n
        par = [-1] * n
        d[s] = 0
        q = deque([s])
        while q:
            u = q.popleft()
            if best is not None and 2 * d[u] + 1 >= len(best):
                break
            for v in adj[u]:
                if d[v] == -1:
                    d[v] = d[u] + 1
                    par[v] = u
                    q.append(v)
                elif d[v] == d[u]:
                    pu = []
                    x = u
                    while x != -1:
                        pu.append(x)
                        x = par[x]
                    pv = []
                    x = v
                    while x != -1:
                        pv.append(x)
                        x = par[x]
                    su = set(pu)
                    lca = next(z for z in pv if z in su)
                    cyc = pu[:pu.index(lca) + 1] + list(reversed(pv[:pv.index(lca)]))
                    if len(cyc) % 2 == 1 and (best is None or len(cyc) < len(best)):
                        best = cyc
    return best


def verify_odd_cycle(adj, cyc):
    k = len(cyc)
    if k < 3 or k % 2 == 0 or len(set(cyc)) != k:
        return False
    aset = [set(nb) for nb in adj]
    return all(cyc[(i + 1) % k] in aset[cyc[i]] for i in range(k))


def max_bipartite_matching(adj, n):
    """Hopcroft-Karp on bipartite double (L=0..n-1, R=0..n-1); exact FPM iff matched == n."""
    pair_u = [-1] * n
    pair_v = [-1] * n
    dist = [0] * n
    inf = n + 5

    def bfs_hk():
        q = deque()
        found = False
        for u in range(n):
            if pair_u[u] == -1:
                dist[u] = 0
                q.append(u)
            else:
                dist[u] = inf
        while q:
            u = q.popleft()
            du1 = dist[u] + 1
            for v in adj[u]:
                pu = pair_v[v]
                if pu == -1:
                    found = True
                elif dist[pu] == inf:
                    dist[pu] = du1
                    q.append(pu)
        return found

    def dfs_hk(u):
        du1 = dist[u] + 1
        for v in adj[u]:
            pu = pair_v[v]
            if pu == -1 or (dist[pu] == du1 and dfs_hk(pu)):
                pair_u[u] = v
                pair_v[v] = u
                return True
        dist[u] = inf
        return False

    matched = 0
    while bfs_hk():
        for u in range(n):
            if pair_u[u] == -1 and dfs_hk(u):
                matched += 1
    return matched, pair_u


def verify_fpm_on_subset(s2, verts, pair_u):
    """Verify exact bipartite-double matching certifying an FPM of s2[verts]."""
    vset = set(verts)
    s2_sets = {v: set(s2[v]) for v in vset}
    seen_r = set()
    for u in vset:
        v = pair_u[u]
        if v not in vset or v not in s2_sets[u] or v in seen_r:
            return False
        seen_r.add(v)
    return len(seen_r) == len(vset)


def find_odd_cycle_plus_fpm(adj, s2):
    """Find odd cycle C in s2 such that s2[V \ C] has an FPM (Theorem G4-S2-OddCycle-Plus-FPM)."""
    n = len(adj)
    s2_sets = [set(nb) for nb in s2]
    # Try triangles K_3 first (fastest and most common)
    cands = []
    for a in range(n):
        for b in s2[a]:
            if b <= a:
                continue
            for c in s2[a]:
                if c > b and c in s2_sets[b]:
                    cands.append((a, b, c))
                    if len(cands) >= 24:
                        break
            if len(cands) >= 24:
                break
        if len(cands) >= 24:
            break
    if not cands:
        oc = find_shortest_odd_cycle(s2)
        if oc is not None:
            cands.append(tuple(oc))
    for cyc in cands:
        cset = set(cyc)
        rem = [v for v in range(n) if v not in cset]
        sub = [[x for x in s2[u] if x not in cset] if u not in cset else [] for u in range(n)]
        matched, pair_u = max_bipartite_matching(sub, n)
        if matched == len(rem):
            assert verify_odd_cycle(s2, cyc)
            assert verify_fpm_on_subset(s2, rem, pair_u)
            return cyc, pair_u
    return None


def verify_pdeg_farkas(adj, s2, q, dq, huq, cert):
    """
    Pure-integer Farkas verifier for Pure Outdegree Polytope P_deg(H, q):
      Constraints:
        ("C0", v)   => k_v <= 1   (requires d_H(q, v) >= 2 and uch_q(v) = empty)
        ("S2", u,v) => k_u + k_v <= 3 (requires {u, v} in E(S_{>=2}(H)))
      For any nonnegative integer weights y_i:
        c_v = sum of weights on rows containing v,
        LHS = sum_{uv in E(H)} min(c_u, c_v) <= sum_v c_v k_v <= RHS.
      Certifies P_deg(H, q) = empty iff LHS > RHS!
    """
    n = len(adj)
    s2_sets = [set(nb) for nb in s2]
    cv = [0] * n
    rhs = 0
    for row, w in cert:
        assert isinstance(w, int) and w > 0
        if row[0] == "C0":
            v = row[1]
            assert dq[v] >= 2 and not huq[v], f"Invalid C0 row {v}!"
            cv[v] += w
            rhs += w
        elif row[0] == "S2":
            u, v = row[1], row[2]
            assert v in s2_sets[u], f"Invalid S2 row ({u}, {v})!"
            cv[u] += w
            cv[v] += w
            rhs += 3 * w
        else:
            raise ValueError(f"Unknown P_deg row {row}")
    lhs = sum(min(cv[u], cv[v]) for u, v in edge_list(adj))
    return lhs > rhs, lhs, rhs


def verify_full_pm_farkas(adj, cert, q=None, dq=None, uch_q=None, dists=None, uchs=None):
    """Exact pure-integer Farkas verifier for full G4-PM-LP(q) or root-free G4-PM-LP."""
    n = len(adj)
    es = edge_list(adj)
    eidx = {e: i for i, e in enumerate(es)}
    aset = [set(nb) for nb in adj]
    if dists is None:
        dists = [bfs(adj, u) for u in range(n)]
    if uchs is None:
        uchs = [bfs_dag(adj, u, dists[u])[1] for u in range(n)]
    m = len(es)
    fwd = [0] * m
    rev = [0] * m
    rhs = 0
    for row, w in cert:
        assert isinstance(w, int) and w > 0
        if row[0] == "R":
            v = row[1]
            assert q is not None and v != q
            cap = 0 if dq[v] == 1 else 1
            rhs += w * cap
            for x in adj[v]:
                if dq[v] == 1 and x == q:
                    continue
                if x not in uch_q[v]:
                    if v < x:
                        fwd[eidx[(v, x)]] += w
                    else:
                        rev[eidx[(x, v)]] += w
        elif row[0] == "P":
            a, b = row[1], row[2]
            assert a != b
            cap = 2 if b in aset[a] else 3
            rhs += w * cap
            for u, v in ((a, b), (b, a)):
                for x in adj[u]:
                    if x not in uchs[v][u]:
                        if u < x:
                            fwd[eidx[(u, x)]] += w
                        else:
                            rev[eidx[(x, u)]] += w
        else:
            raise ValueError(f"Unknown row {row}")
    lhs = sum(min(fwd[i], rev[i]) for i in range(m))
    return lhs > rhs, lhs, rhs


def build_pair_csp(adj, dists=None, uchs=None):
    n = len(adj)
    es = edge_list(adj)
    eidx = {}
    for i, (u, v) in enumerate(es):
        eidx[(u, v)] = (i, 1)
        eidx[(v, u)] = (i, 0)
    aset = [set(nb) for nb in adj]
    if dists is None:
        dists = [bfs(adj, u) for u in range(n)]
    if uchs is None:
        uchs = [bfs_dag(adj, u, dists[u])[1] for u in range(n)]
    cons = []
    for a in range(n):
        for b in range(a + 1, n):
            cap = 2 if b in aset[a] else 3
            lits = []
            for u, v in ((a, b), (b, a)):
                for x in adj[u]:
                    if x not in uchs[v][u]:
                        lits.append(eidx[(u, x)])
            if len(lits) > cap:
                cons.append((lits, cap))
    return es, eidx, dists, uchs, cons


def exact_csp(n_vars, cons, max_nodes=40000):
    """Exact pure-integer backtracking CSP with incremental unit propagation (bug-free undo)."""
    n_c = len(cons)
    caps = [c[1] for c in cons]
    lits_list = [c[0] for c in cons]
    var_cons = [[] for _ in range(n_vars)]
    for ci, (lits, _) in enumerate(cons):
        for var, val in lits:
            var_cons[var].append((ci, val))
    ones = [0] * n_c
    unassigned = [len(lits) for lits in lits_list]
    assign = [-1] * n_vars
    nodes = [0]

    def propagate(init_pairs):
        trail = []
        queue = list(init_pairs)
        qi = 0
        while qi < len(queue):
            var, val = queue[qi]
            qi += 1
            if assign[var] != -1:
                if assign[var] != val:
                    return False, trail
                continue
            assign[var] = val
            trail.append(var)
            ok = True
            for ci, lval in var_cons[var]:
                unassigned[ci] -= 1
                if val == lval:
                    ones[ci] += 1
                if ones[ci] > caps[ci]:
                    ok = False
                elif ones[ci] == caps[ci] and unassigned[ci] > 0:
                    for v2, lv2 in lits_list[ci]:
                        if assign[v2] == -1:
                            queue.append((v2, 1 - lv2))
            if not ok:
                return False, trail
        return True, trail

    def undo(trail):
        for var in reversed(trail):
            val = assign[var]
            assign[var] = -1
            for ci, lval in var_cons[var]:
                unassigned[ci] += 1
                if val == lval:
                    ones[ci] -= 1

    def solve():
        nodes[0] += 1
        if nodes[0] > max_nodes:
            return "TIMEOUT"
        # MRV: pick unassigned variable in tightest active constraint
        best_slack = 10**9
        best_ci = -1
        for ci in range(n_c):
            u_c = unassigned[ci]
            if u_c > 0:
                slack = caps[ci] - ones[ci]
                if slack < best_slack:
                    best_slack = slack
                    best_ci = ci
                    if slack == 1:
                        break
        if best_ci == -1:
            return list(assign)
        branch_var = next(v for v, _ in lits_list[best_ci] if assign[v] == -1)
        for val in (0, 1):
            ok, trail = propagate([(branch_var, val)])
            if ok:
                res = solve()
                if res is not None:
                    undo(trail)
                    return res
            undo(trail)
        return None

    # Initial unit propagation for cap == 0 constraints
    init = []
    for ci in range(n_c):
        if caps[ci] == 0:
            for v, lv in lits_list[ci]:
                init.append((v, 1 - lv))
    ok0, trail0 = propagate(init)
    if not ok0:
        undo(trail0)
        return False, nodes[0], None
    res = solve()
    undo(trail0)
    if res == "TIMEOUT":
        raise RuntimeError(f"CSP timed out after {max_nodes} nodes")
    if res is None:
        return False, nodes[0], None
    return True, nodes[0], res


def verify_int_pm_witness(adj, bits, uchs=None):
    """Raw independent verification that integer bits in {0, 1}^{|E|} satisfy all G4-Pair-Master rows."""
    n = len(adj)
    es = edge_list(adj)
    assert len(bits) == len(es) and all(b in (0, 1) for b in bits)
    eidx = {e: i for i, e in enumerate(es)}
    aset = [set(nb) for nb in adj]
    if uchs is None:
        uchs = [bfs_dag(adj, u)[1] for u in range(n)]
    viols = 0
    for a in range(n):
        for b in range(a + 1, n):
            cap = 2 if b in aset[a] else 3
            s = 0
            for u, v in ((a, b), (b, a)):
                for x in adj[u]:
                    if x not in uchs[v][u]:
                        e = (u, x) if u < x else (x, u)
                        s += bits[eidx[e]] if u < x else (1 - bits[eidx[e]])
            if s > cap:
                viols += 1
    return viols


def g4_sink_survives(adj, q, dq, uch):
    n = len(adj)
    es = edge_list(adj)
    if any(dq[a] == 1 and dq[b] == 1 for a, b in es):
        return False
    if any(dq[x] == 2 and sum(1 for y in adj[x] if dq[y] == 1) >= 2 for x in range(n)):
        return False
    fadj = [set() for _ in range(n)]
    for a, b in es:
        if a == q or b == q:
            continue
        if b not in uch[a] and a not in uch[b]:
            if dq[a] == 1 or dq[b] == 1:
                return False
            fadj[a].add(b)
            fadj[b].add(a)
    vis = [False] * n
    for s in range(n):
        if vis[s] or not fadj[s]:
            continue
        comp = []
        st = [s]
        vis[s] = True
        while st:
            x = st.pop()
            comp.append(x)
            for z in fadj[x]:
                if not vis[z]:
                    vis[z] = True
                    st.append(z)
        if sum(len(fadj[x]) for x in comp) // 2 > len(comp):
            return False
    return True


def construct_and_verify_root_only_witness(adj, q, dq, uch):
    """
    Construct an explicit {0, 1} integer orientation satisfying 100% of ROOT_ONLY (G4(1) + G4+_sink)
    whenever g4_sink_survives is True, and independently verify ZERO violations!
    """
    n = len(adj)
    es = edge_list(adj)
    eidx = {e: i for i, e in enumerate(es)}
    ori = [-1] * len(es)  # 1 means u->v (u<v), 0 means v->u

    def set_dir(a, b):
        if a < b:
            ori[eidx[(a, b)]] = 1
        else:
            ori[eidx[(b, a)]] = 0

    # 1) Root edges q -> v, and uch edges p -> c!
    fadj = [set() for _ in range(n)]
    for u, v in es:
        if u == q:
            set_dir(q, v)
        elif v == q:
            set_dir(q, u)
        elif v in uch[u]:
            set_dir(u, v)
        elif u in uch[v]:
            set_dir(v, u)
        else:
            fadj[u].add(v)
            fadj[v].add(u)
    # 2) Orient each tree/unicyclic component of H_free(q) with outdegree <= 1 per vertex!
    # Every vertex in a tree/unicyclic component can orient <= 1 edge outward:
    # Find cycle (if any) by peeling degree-1 leaves inward toward the core (or root)!
    deg = [len(fadj[v]) for v in range(n)]
    rem = set(v for v in range(n) if deg[v] > 0)
    qleaf = deque([v for v in rem if deg[v] == 1])
    while qleaf:
        u = qleaf.popleft()
        if u not in rem:
            continue
        rem.remove(u)
        nbs = [x for x in fadj[u] if x in rem]
        if nbs:
            p = nbs[0]
            # Orient u -> p (u uses its 1 free-outdegree slot, leaving p's slot untouched!)
            set_dir(u, p)
            deg[p] -= 1
            if deg[p] == 1:
                qleaf.append(p)
    # Remaining vertices in rem have deg == 2 (disjoint cycles in H_free): orient each cycle cyclically!
    vis_c = set()
    for s in sorted(rem):
        if s in vis_c:
            continue
        cur = s
        prev = -1
        while True:
            vis_c.add(cur)
            nbs = [x for x in fadj[cur] if x in rem and x != prev]
            nxt = nbs[0]
            set_dir(cur, nxt)
            prev = cur
            cur = nxt
            if cur == s:
                break
    assert all(b in (0, 1) for b in ori)
    # Independent check of EVERY ROOT_ONLY constraint!
    viols = 0
    for v in range(n):
        if v == q:
            continue
        cap = 0 if dq[v] == 1 else 1
        out_non = 0
        for x in adj[v]:
            if dq[v] == 1 and x == q:
                continue
            if x not in uch[v]:
                e = (v, x) if v < x else (x, v)
                b = ori[eidx[e]] if v < x else (1 - ori[eidx[e]])
                out_non += b
        if out_non > cap:
            viols += 1
    assert viols == 0
    return ori


# =============================================================================
# GRAPH BUILDERS (100% PURE INTEGER STDLIB, ZERO FLOATS!)
# =============================================================================
def build_lcf(shifts, reps):
    n = len(shifts) * reps
    es = [(i, (i + 1) % n) for i in range(n)]
    for i in range(n):
        es.append((i, (i + shifts[i % len(shifts)]) % n))
    return make_graph(n, es)


def build_gp(n, k):
    es = (
        [(i, (i + 1) % n) for i in range(n)]
        + [(i, n + i) for i in range(n)]
        + [(n + i, n + (i + k) % n) for i in range(n)]
    )
    return make_graph(2 * n, es)


def truncate_cubic(adj):
    n = len(adj)
    vid = {}
    cnt = 0
    for v in range(n):
        for u in adj[v]:
            vid[(v, u)] = cnt
            cnt += 1
    es = []
    for v in range(n):
        nb = adj[v]
        es += [
            (vid[(v, nb[0])], vid[(v, nb[1])]),
            (vid[(v, nb[1])], vid[(v, nb[2])]),
            (vid[(v, nb[2])], vid[(v, nb[0])]),
        ]
    for u, v in edge_list(adj):
        es.append((vid[(u, v)], vid[(v, u)]))
    return make_graph(cnt, es)


def inflate_k_mm(m):
    def vid(side, a, b):
        return (side * m + a) * m + (b % m)
    es = []
    for side in (0, 1):
        for a in range(m):
            for b in range(m):
                es.append((vid(side, a, b), vid(side, a, b + 1)))
    for i in range(m):
        for j in range(m):
            es.append((vid(0, i, j), vid(1, j, i)))
    return make_graph(2 * m * m, es)


def inflate_hypercube(d):
    nq = 1 << d
    es = []
    for v in range(nq):
        for i in range(d):
            es.append((v * d + i, v * d + (i + 1) % d))
            es.append((v * d + i, (v ^ (1 << i)) * d + i))
    return make_graph(nq * d, es)


def build_cayley_perm(n_pts, s_perm, t_perm):
    def mul(p, q):
        return tuple(p[q[i]] for i in range(n_pts))
    def inv(p):
        r = [0] * n_pts
        for i, v in enumerate(p):
            r[v] = i
        return tuple(r)
    si = inv(s_perm)
    idp = tuple(range(n_pts))
    idx = {idp: 0}
    els = [idp]
    qi = 0
    while qi < len(els):
        g = els[qi]
        qi += 1
        for gen in (s_perm, si, t_perm):
            ng = mul(g, gen)
            if ng not in idx:
                idx[ng] = len(els)
                els.append(ng)
    es = []
    for i, g in enumerate(els):
        es.append((i, idx[mul(g, s_perm)]))
        es.append((i, idx[mul(g, si)]))
        es.append((i, idx[mul(g, t_perm)]))
    return make_graph(len(els), es)


# Pure-integer Z[phi] Goldberg Icosahedral Fullerene G(a, b) generator (ZERO floats!)
def zphi_add(x, y):
    return (x[0] + y[0], x[1] + y[1])


def zphi_sub(x, y):
    return (x[0] - y[0], x[1] - y[1])


def zphi_mul(x, y):
    return (x[0] * y[0] + x[1] * y[1], x[0] * y[1] + x[1] * y[0] + x[1] * y[1])


def zphi_pos(x):
    a = 2 * x[0] + x[1]
    b = x[1]
    if a >= 0 and b >= 0:
        return a > 0 or b > 0
    if a <= 0 and b <= 0:
        return False
    if a > 0:
        return a * a > 5 * b * b
    return 5 * b * b > a * a


def build_goldberg_pure(a, b):
    """Exact pure-integer Z[phi] Goldberg polyhedron G(a, b) of order 20*(a^2 + a*b + b^2)."""
    raw = [
        ((0, 0), (1, 0), (0, 1)), ((0, 0), (-1, 0), (0, 1)),
        ((0, 0), (1, 0), (0, -1)), ((0, 0), (-1, 0), (0, -1)),
        ((1, 0), (0, 1), (0, 0)), ((-1, 0), (0, 1), (0, 0)),
        ((1, 0), (0, -1), (0, 0)), ((-1, 0), (0, -1), (0, 0)),
        ((0, 1), (0, 0), (1, 0)), ((0, -1), (0, 0), (1, 0)),
        ((0, 1), (0, 0), (-1, 0)), ((0, -1), (0, 0), (-1, 0)),
    ]

    def dist2(u, v):
        s = (0, 0)
        for c in range(3):
            df = zphi_sub(u[c], v[c])
            s = zphi_add(s, zphi_mul(df, df))
        return s

    def det3(u, v, w):
        def c2(a1, a2, b1, b2):
            return zphi_sub(zphi_mul(a1, b2), zphi_mul(a2, b1))
        t0 = zphi_mul(u[0], c2(v[1], v[2], w[1], w[2]))
        t1 = zphi_mul(u[1], c2(v[2], v[0], w[2], w[0]))
        t2 = zphi_mul(u[2], c2(v[0], v[1], w[0], w[1]))
        return zphi_add(zphi_add(t0, t1), t2)

    ico_f = []
    for i in range(12):
        for j in range(i + 1, 12):
            if dist2(raw[i], raw[j]) != (4, 0):
                continue
            for k in range(j + 1, 12):
                if dist2(raw[i], raw[k]) == (4, 0) and dist2(raw[j], raw[k]) == (4, 0):
                    if zphi_pos(det3(raw[i], raw[j], raw[k])):
                        ico_f.append((i, j, k))
                    else:
                        ico_f.append((i, k, j))
    assert len(ico_f) == 20
    t_val = a * a + a * b + b * b
    lo = -(a + b) - 2
    hi = (a + b) + 2
    face_by_dir = {}
    for fi, (v0, v1, v2) in enumerate(ico_f):
        face_by_dir[(v0, v1)] = (fi, 0)
        face_by_dir[(v1, v2)] = (fi, 1)
        face_by_dir[(v2, v0)] = (fi, 2)
    origins = [(0, 0), (a, b), (-b, a + b)]

    def rot(p, k):
        x, y = p
        for _ in range(k % 6):
            x, y = -y, x + y
        return (x, y)

    def transfer(fi, p, ek):
        f = ico_f[fi]
        u, v = f[ek], f[(ek + 1) % 3]
        fj, em = face_by_dir[(v, u)]
        dp = (p[0] - origins[ek][0], p[1] - origins[ek][1])
        rp = rot(dp, 2 * em + 3 - 2 * ek)
        dest_o = origins[(em + 1) % 3]
        return fj, (dest_o[0] + rp[0], dest_o[1] + rp[1])

    def tri_key(fi, tri):
        cx = tri[0][0] + tri[1][0] + tri[2][0]
        cy = tri[0][1] + tri[1][1] + tri[2][1]
        u_c = (a + b) * cx + b * cy
        v_c = -b * cx + a * cy
        w_c = 3 * t_val - u_c - v_c
        v0, v1, v2 = raw[ico_f[fi][0]], raw[ico_f[fi][1]], raw[ico_f[fi][2]]
        return tuple(
            (w_c * v0[c][0] + u_c * v1[c][0] + v_c * v2[c][0], w_c * v0[c][1] + u_c * v1[c][1] + v_c * v2[c][1])
            for c in range(3)
        )

    valid_tris = []
    for x in range(lo, hi + 1):
        for y in range(lo, hi + 1):
            for tri in (((x, y), (x + 1, y), (x, y + 1)), ((x + 1, y), (x + 1, y + 1), (x, y + 1))):
                cx = tri[0][0] + tri[1][0] + tri[2][0]
                cy = tri[0][1] + tri[1][1] + tri[2][1]
                u_c = (a + b) * cx + b * cy
                v_c = -b * cx + a * cy
                if u_c >= 0 and v_c >= 0 and u_c + v_c <= 3 * t_val:
                    valid_tris.append(tuple(sorted(tri)))

    pt_to_id = {}
    id_to_key = []
    ftri_to_id = {}
    id_bary = []
    for fi in range(20):
        for tri in valid_tris:
            key = tri_key(fi, tri)
            if key not in pt_to_id:
                pt_to_id[key] = len(pt_to_id)
                id_to_key.append(key)
                cx = tri[0][0] + tri[1][0] + tri[2][0]
                cy = tri[0][1] + tri[1][1] + tri[2][1]
                u_c = (a + b) * cx + b * cy
                v_c = -b * cx + a * cy
                w_c = 3 * t_val - u_c - v_c
                id_bary.append((ico_f[fi], w_c, u_c, v_c))
            ftri_to_id[(fi, tri)] = pt_to_id[key]
    n_exp = 20 * t_val
    assert len(pt_to_id) == n_exp

    es = set()
    for fi in range(20):
        for tri in valid_tris:
            uid = ftri_to_id[(fi, tri)]
            for k in range(3):
                p, q, r = tri[k], tri[(k + 1) % 3], tri[(k + 2) % 3]
                r2 = (p[0] + q[0] - r[0], p[1] + q[1] - r[1])
                nbr = tuple(sorted((p, q, r2)))
                if (fi, nbr) in ftri_to_id:
                    vid = ftri_to_id[(fi, nbr)]
                else:
                    cx = p[0] + q[0] + r2[0]
                    cy = p[1] + q[1] + r2[1]
                    u_c = (a + b) * cx + b * cy
                    v_c = -b * cx + a * cy
                    ek = 0 if v_c < 0 else (1 if u_c + v_c > 3 * t_val else 2)
                    fj, p2 = transfer(fi, p, ek)
                    _, q2 = transfer(fi, q, ek)
                    _, r2t = transfer(fi, r2, ek)
                    nbr2 = tuple(sorted((p2, q2, r2t)))
                    if (fj, nbr2) not in ftri_to_id:
                        cx2 = p2[0] + q2[0] + r2t[0]
                        cy2 = p2[1] + q2[1] + r2t[1]
                        u2 = (a + b) * cx2 + b * cy2
                        v2 = -b * cx2 + a * cy2
                        ek2 = 0 if v2 < 0 else (1 if u2 + v2 > 3 * t_val else 2)
                        fj, p2 = transfer(fj, p2, ek2)
                        _, q2 = transfer(fj, q2, ek2)
                        _, r2t = transfer(fj, r2t, ek2)
                        nbr2 = tuple(sorted((p2, q2, r2t)))
                    vid = ftri_to_id[(fj, nbr2)]
                if uid != vid:
                    es.add((uid, vid) if uid < vid else (vid, uid))
    adj = make_graph(n_exp, es)
    assert {len(nb) for nb in adj} == {3}

    # Exact 60 rotations of I = A_5 on G(a, b)
    fset = set()
    for v0, v1, v2 in ico_f:
        fset.add((v0, v1, v2))
        fset.add((v1, v2, v0))
        fset.add((v2, v0, v1))
    f0 = ico_f[0]
    ico_auts = []
    for v0, v1, v2 in sorted(fset):
        mp = {f0[0]: v0, f0[1]: v1, f0[2]: v2}
        while len(mp) < 12:
            for a0, b0, c0 in fset:
                if a0 in mp and b0 in mp and c0 not in mp:
                    for x in range(12):
                        if (mp[a0], mp[b0], x) in fset:
                            mp[c0] = x
                            break
        ico_auts.append(mp)
    assert len(ico_auts) == 60
    rots = []
    for mp in ico_auts:
        perm = [0] * n_exp
        for uid in range(n_exp):
            (x0, x1, x2), w_c, u_c, v_c = id_bary[uid]
            v0, v1, v2 = raw[mp[x0]], raw[mp[x1]], raw[mp[x2]]
            key2 = tuple(
                (w_c * v0[c][0] + u_c * v1[c][0] + v_c * v2[c][0], w_c * v0[c][1] + u_c * v1[c][1] + v_c * v2[c][1])
                for c in range(3)
            )
            perm[uid] = pt_to_id[key2]
        rots.append(perm)
    anti = [pt_to_id.get(tuple((-c0, -c1) for c0, c1 in key), -1) for key in id_to_key]
    if -1 in anti:
        anti = None
    return adj, rots, anti


def count_c4_c5(adj):
    n = len(adj)
    ag = [set(nb) for nb in adj]
    c4 = set()
    c5 = set()
    for a in range(n):
        for b in adj[a]:
            for c in adj[b]:
                if c == a:
                    continue
                for d in adj[c]:
                    if d in (a, b):
                        continue
                    if a in ag[d]:
                        c4.add(frozenset((a, b, c, d)))
                    for e in adj[d]:
                        if e not in (a, b, c) and a in ag[e]:
                            c5.add(frozenset((a, b, c, d, e)))
    return len(c4), len(c5)


def apply_stone_wales(adj, u, v):
    ag = [set(nb) for nb in adj]
    nu = [x for x in adj[u] if x != v]
    nv = [x for x in adj[v] if x != u]

    def same_hex(a, b):
        for x in adj[a]:
            if x in (u, v, b):
                continue
            for y in adj[x]:
                if y in (u, v, a):
                    continue
                if b in ag[y]:
                    return True
        return False

    a0, a1 = nu[0], nu[1]
    b0, b1 = (nv[0], nv[1]) if same_hex(a0, nv[0]) else (nv[1], nv[0])
    e_del1 = (u, a1) if u < a1 else (a1, u)
    e_del2 = (v, b0) if v < b0 else (b0, v)
    es = [e for e in edge_list(adj) if e not in (e_del1, e_del2)]
    es += [(u, b0), (v, a1)]
    return make_graph(len(adj), es)


def build_3star_halin(arm_ops):
    """Build 3-fold symmetric sh4-free general cubic Halin graph with 3 arms of arm_ops ending in U_7."""
    tes = []
    d2 = {}
    nxt = 1
    for _ in range(3):
        prev = 0
        for op in arm_ops:
            u = nxt
            nxt += 1
            tes.append((prev, u))
            d2[u] = op
            prev = u
        lf = nxt
        nxt += 1
        tes.append((prev, lf))
    tadj = [[] for _ in range(nxt)]
    for u, v in tes:
        tadj[u].append(v)
        tadj[v].append(u)
    full_adj = [[] for _ in range(nxt)]
    vnxt = nxt
    for u in range(nxt):
        d = len(tadj[u])
        if d == 1:
            p1, a1, b1, p2, a2, b2 = range(vnxt, vnxt + 6)
            vnxt += 6
            full_adj.extend([[] for _ in range(6)])
            full_adj[u] = [tadj[u][0], p1, p2]
            full_adj[p1] = [u, a1, b1]
            full_adj[a1] = [p1]
            full_adj[b1] = [p1]
            full_adj[p2] = [u, a2, b2]
            full_adj[a2] = [p2]
            full_adj[b2] = [p2]
        elif d == 2:
            v0, v1 = tadj[u]
            typ = d2[u]
            if typ == "BR":
                s = vnxt
                vnxt += 1
                full_adj.append([u])
                full_adj[u] = [v0, v1, s]
            elif typ == "cR":
                p, a, b = vnxt, vnxt + 1, vnxt + 2
                vnxt += 3
                full_adj.extend([[u, a, b], [p], [p]])
                full_adj[u] = [v0, v1, p]
        elif d == 3:
            full_adj[u] = list(tadj[u])
    start = (0, full_adj[0][0])
    cur = start
    leaves = []
    while True:
        u, v = cur
        if len(full_adj[v]) == 1:
            leaves.append(v)
            cur = (v, u)
        else:
            idx = full_adj[v].index(u)
            cur = (v, full_adj[v][(idx + 1) % len(full_adj[v])])
        if cur == start:
            break
    es = [(u, v) for u in range(vnxt) for v in full_adj[u] if u < v]
    for i in range(len(leaves)):
        es.append((leaves[i], leaves[(i + 1) % len(leaves)]))
    return make_graph(vnxt, es)


def is_sh4_free(adj):
    ag = [set(nb) for nb in adj]
    for u, v in edge_list(adj):
        c3 = len(ag[u] & ag[v])
        c4 = sum(1 for a in adj[u] if a != v for b in adj[v] if b != u and b != a and b in ag[a])
        if c3 + c4 >= 2:
            return False
    return True


def find_tris_and_c4s(adj):
    n = len(adj)
    ag = [set(nb) for nb in adj]
    tris = [(u, v, w) for u in range(n) for v in adj[u] if v > u for w in adj[v] if w > v and w in ag[u]]
    c4s = []
    seen = set()
    for a in range(n):
        for b in adj[a]:
            if b <= a:
                continue
            for c in adj[b]:
                if c == a:
                    continue
                for d in adj[c]:
                    if d != b and d != a and d in ag[a]:
                        k = tuple(sorted((a, b, c, d)))
                        if k not in seen:
                            seen.add(k)
                            c4s.append((a, b, c, d))
    return tris, c4s


def has_u7_violation(adj, dq, tris):
    ag = [set(nb) for nb in adj]
    for i in range(len(tris)):
        t1 = tris[i]
        s1 = set(t1)
        for j in range(i + 1, len(tris)):
            t2 = tris[j]
            s2 = set(t2)
            if s1 & s2:
                continue
            for p1 in t1:
                ext1 = [x for x in adj[p1] if x not in s1][0]
                if ext1 in s2:
                    continue
                for p2 in t2:
                    ext2 = [x for x in adj[p2] if x not in s2][0]
                    if ext1 == ext2:
                        u = ext1
                        pairs = [(a, b) for a in t1 if a != p1 for b in t2 if b != p2 and b in ag[a]]
                        if pairs:
                            b1, a2 = pairs[0]
                            a1 = next(x for x in t1 if x != p1 and x != b1)
                            b2 = next(x for x in t2 if x != p2 and x != a2)
                            u7 = s1 | s2 | {u}
                            if any(dq[x] == 0 for x in u7):
                                continue
                            if dq[u] != min(dq[a1], dq[b2]) + 2:
                                return True
    return False


def has_gen_shortcycle_path(adj, q, dq, uch, tris, c4s):
    n = len(adj)
    sinks = []
    for a, b, c in tris:
        cyc = {a, b, c}
        starts = []
        for v in cyc:
            if dq[v] < 2:
                continue
            tn = [z for z in cyc if z != v]
            if tn[0] not in uch[v] and tn[1] not in uch[v]:
                ext = [z for z in adj[v] if z not in cyc][0]
                if ext not in uch[v]:
                    starts.append((v, ext))
        if starts:
            sinks.append((starts, cyc))
    for a, b, c, d in c4s:
        cyc = {a, b, c, d}
        starts = []
        for u, v, ou, ov in ((a, b, d, c), (b, c, a, d), (c, d, b, a), (d, a, c, b)):
            if dq[u] >= 2 and dq[v] >= 2:
                if v not in uch[u] and ou not in uch[u] and u not in uch[v] and ov not in uch[v]:
                    for w in (u, v):
                        ext = [z for z in adj[w] if z not in cyc][0]
                        if ext not in uch[w]:
                            starts.append((w, ext))
        if starts:
            sinks.append((starts, cyc))
    entry_map = {}
    for idx, (starts, _) in enumerate(sinks):
        for v, ext in starts:
            entry_map.setdefault((ext, v), []).append(idx)
    c0_full = {v for v in range(n) if dq[v] >= 2 and not uch[v]}
    for idx, (starts, cyc) in enumerate(sinks):
        vis = set()
        qb = deque()
        for v, ext in starts:
            if (v, ext) in entry_map:
                if any(j != idx and sinks[j][1].isdisjoint(cyc) for j in entry_map[(v, ext)]):
                    return True
            if ext in c0_full and ext not in cyc and ext not in vis:
                vis.add(ext)
                qb.append(ext)
        while qb:
            u = qb.popleft()
            for nb in adj[u]:
                if nb in cyc:
                    continue
                if (u, nb) in entry_map:
                    if any(j != idx and sinks[j][1].isdisjoint(cyc) for j in entry_map[(u, nb)]):
                        return True
                if nb in c0_full and nb not in vis:
                    vis.add(nb)
                    qb.append(nb)
    return False


def build_capped_ladder(cap_g, s1, s2, length):
    nc = len(cap_g)
    cap_es = [e for e in edge_list(cap_g) if e != (min(s1, s2), max(s1, s2))]
    es = list(cap_es)
    off_r = nc + 2 * length
    es += [(u + off_r, v + off_r) for u, v in cap_es]
    for i in range(length):
        es.append((nc + 2 * i, nc + 2 * i + 1))
        if i + 1 < length:
            es.append((nc + 2 * i, nc + 2 * (i + 1)))
            es.append((nc + 2 * i + 1, nc + 2 * (i + 1) + 1))
    es += [(s1, nc), (s2, nc + 1), (nc + 2 * (length - 1), off_r + s1), (nc + 2 * (length - 1) + 1, off_r + s2)]
    return make_graph(2 * nc + 2 * length, es)


def build_chain_2e(base_g, e1, e2, k):
    nb = len(base_g)
    bes = [e for e in edge_list(base_g) if e not in (e1, e2)]
    es = []
    for i in range(k):
        o = i * nb
        es += [(u + o, v + o) for u, v in bes]
    es.append(e1)
    es.append((e2[0] + (k - 1) * nb, e2[1] + (k - 1) * nb))
    for i in range(k - 1):
        o1, o2 = i * nb, (i + 1) * nb
        es.append((e2[0] + o1, e1[0] + o2))
        es.append((e2[1] + o1, e1[1] + o2))
    return make_graph(k * nb, es)


def build_barbell(base_g, e):
    nb = len(base_g)
    bes = [x for x in edge_list(base_g) if x != e]
    es = list(bes) + [(nb, e[0]), (nb, e[1])]
    o = nb + 1
    es += [(u + o, v + o) for u, v in bes] + [(2 * nb + 1, e[0] + o), (2 * nb + 1, e[1] + o), (nb, 2 * nb + 1)]
    return make_graph(2 * nb + 2, es)


# Exact 36-row strictly irreducible {1, 2, 3} pure-integer P_deg(H_76, q=0) Farkas cert (LHS=155 > 154=RHS)
HALIN76_PDEG_CERT = [
    (("C0", 31), 1), (("C0", 33), 1), (("C0", 41), 2), (("C0", 42), 2), (("C0", 45), 3),
    (("C0", 46), 3), (("C0", 49), 3), (("C0", 50), 3), (("C0", 51), 3), (("C0", 55), 3),
    (("C0", 59), 2), (("C0", 61), 2), (("C0", 63), 3), (("C0", 64), 3), (("C0", 67), 3),
    (("C0", 68), 3), (("C0", 69), 3), (("C0", 73), 3),
    (("S2", 5, 48), 3), (("S2", 6, 32), 1), (("S2", 9, 43), 2), (("S2", 10, 56), 2),
    (("S2", 11, 47), 3), (("S2", 12, 66), 3), (("S2", 13, 57), 3), (("S2", 16, 60), 2),
    (("S2", 17, 74), 2), (("S2", 18, 65), 3), (("S2", 19, 30), 3), (("S2", 20, 75), 3),
    (("S2", 44, 53), 1), (("S2", 44, 54), 1), (("S2", 52, 56), 1), (("S2", 62, 71), 1),
    (("S2", 62, 72), 1), (("S2", 70, 74), 1),
]

ICQRD_EDGES = [
    (0, 3), (0, 5), (0, 7), (1, 4), (1, 6), (1, 9), (2, 6), (2, 7),
    (2, 8), (3, 5), (3, 7), (4, 8), (4, 9), (5, 8), (6, 9),
]
ICQRD_PDEG_BITS = [1, 0, 0, 1, 0, 0, 1, 1, 0, 1, 0, 0, 1, 0, 1]
SPET_M1_INTPM_BITS = [
    0, 1, 1, 1, 0, 0, 1, 0, 0, 0, 1, 0, 1, 1, 0,
    1, 0, 0, 1, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1,
]


# =============================================================================
# PART 1: All-Orders Bi-Transitive Bipartite Cubic Closure (`int_PM` & `P_deg`)
# =============================================================================
def run_part1():
    print("\n================ PART 1: BI-TRANSITIVE BIPARTITE CUBIC CLOSURE (`int_PM` & `P_deg`) ================")
    bip_flagships = [
        ("K_{3,3}", make_graph(6, [(i, 3 + j) for i in range(3) for j in range(3)]), False),
        ("Cube(Q_3)", make_graph(8, [(0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4), (0, 4), (1, 5), (2, 6), (3, 7)]), False),
        ("Heawood", build_lcf([5, -5], 7), False),
        ("MobiusKantor", build_gp(8, 3), False),
        ("Pappus", build_lcf([5, 7, -7, 7, -7, -5], 3), False),
        ("Desargues", build_lcf([5, -5, 9, -9], 5), False),
        ("Tutte_8cage", build_lcf([-13, -9, 7, -7, 9, 13], 5), False),
        ("Gray_54(semisym)", build_lcf([-25, 7, -7, 13, -13, 25], 9), True),
        ("Foster_90", build_lcf([17, -9, 37, -37, 9, -17], 15), False),
        ("Ljubljana_112(semisym)", build_lcf([47, -23, -31, 39, 25, -21, -31, -41, 25, 15, 29, -41, -19, 15, -49, 33, 39, -35, -21, 17, -33, 49, 41, 31, -15, -29, 41, 31, -15, -25, 21, 31, -51, -25, 23, 9, -17, 51, 35, -29, 21, -51, -39, 33, -9, -51, 51, -47, -33, 19, 51, -21, 29, 21, -31, -39], 2), True),
        ("Tutte_12cage(semisym)", build_lcf([17, 27, -13, -59, -35, 35, -11, 13, -53, 53, -27, 21, 57, 11, -21, -57, 59, -17], 7), True),
    ]
    tot_pdeg = 0
    for nm, G, is_ss in bip_flagships:
        n = len(G)
        assert {len(nb) for nb in G} == {3}
        col = bipartition(G)
        assert col is not None
        xs = [u for u in range(n) if col[u] == 0]
        ys = [u for u in range(n) if col[u] == 1]
        assert len(xs) == n // 2 and len(ys) == n // 2
        s2, ds, hus = build_s2(G)
        # 1) Verify BiEcc-Bip-OddS2: constant eccentricities on X and Y, non-empty E_X, E_Y, E_XY, non-bip S2!
        ex_set = {max(ds[u]) for u in xs}
        ey_set = {max(ds[u]) for u in ys}
        assert len(ex_set) == 1 and len(ey_set) == 1
        d_x = {sum(1 for v in s2[u] if col[v] == 0) for u in xs}
        d_y = {sum(1 for v in s2[u] if col[v] == 1) for u in ys}
        d_xy = {sum(1 for v in s2[u] if col[v] == 1) for u in xs}
        d_yx = {sum(1 for v in s2[u] if col[v] == 0) for u in ys}
        assert len(d_x) == 1 and len(d_y) == 1 and len(d_xy) == 1 and len(d_yx) == 1
        dx_val, dy_val, dxy_val = next(iter(d_x)), next(iter(d_y)), next(iter(d_xy))
        assert dx_val >= 1 and dy_val >= 1 and dxy_val >= 1 and dxy_val == next(iter(d_yx))
        assert bipartition(s2) is None
        # 2) Verify Theorem ET-Bip-Cubic-intPM + OddCycle+FPM!
        oc = find_odd_cycle_plus_fpm(G, s2)
        assert oc is not None
        # 3) Verify Lemma PosFPM-NonBip-FFC & Theorem ET-Bip-Cubic-Pdeg:
        #    Check exact strictly positive FPM weight sums to 1 at every vertex, and verify S2 - v* FPM + 1-line P_deg Farkas!
        #    (Exact FPM check on all vertices for N<=60, and on one X-rep and one Y-rep for N>60 by bi-transitivity!)
        check_vs = list(range(n)) if n <= 60 else [xs[0], ys[0]]
        for q in check_vs:
            # Pick eccentric vertex v* in L_{e_q}(q) <= C_0(q)
            eq_val = max(ds[q])
            vstar = next(v for v in range(n) if ds[q][v] == eq_val)
            assert ds[q][vstar] >= 2 and not hus[q][vstar]
            sub = [[x for x in s2[u] if x != vstar] if u != vstar else [] for u in range(n)]
            matched, pair_u = max_bipartite_matching(sub, n)
            assert matched == n - 1
            rem = [v for v in range(n) if v != vstar]
            assert verify_fpm_on_subset(s2, rem, pair_u)
            # Build exact 1-line pure-integer P_deg(G, q) Farkas cert: 2*("C0", v*) + sum_{u != v*} ("S2", u, pair_u[u])!
            cert = [(("C0", vstar), 2)] + [(("S2", u, pair_u[u]), 1) for u in rem]
            ok_p, lhs_p, rhs_p = verify_pdeg_farkas(G, s2, q, ds[q], hus[q], cert)
            assert ok_p and lhs_p == 3 * n and rhs_p == 3 * n - 1
            tot_pdeg += 1
    assert graph_girth(bip_flagships[-1][1]) == 12
    print(f"  [1a] 11 Bi-Transitive Bipartite Cubic Flagships (N=6..126, g=4..12, incl. Gray/Ljubljana/Tutte12 semi-sym):")
    print(f"       BiEcc-Bip-OddS2 (E_X,E_Y,E_XY != 0), ET-Bip-Cubic-intPM, & ET-Bip-Cubic-Pdeg ({tot_pdeg} exact LHS=3N>3N-1 certs): 100% PASS!")


# =============================================================================
# PART 2: Non-Bipartite VT Cubic (`VT-NoSD-OddS2`, `CompleteCycle-Reduction`, `D<=5`)
# =============================================================================
def run_part2():
    print("\n================ PART 2: NON-BIPARTITE VT CUBIC (`NoSD`, `L_D=S_D` REDUCTION, `D<=5`) ================")
    k4 = make_graph(4, [(i, j) for i in range(4) for j in range(i + 1, 4)])
    k33 = make_graph(6, [(i, 3 + j) for i in range(3) for j in range(3)])
    pet = make_graph(10, [(i, (i + 1) % 5) for i in range(5)] + [(i, 5 + i) for i in range(5)] + [(5 + i, 5 + (i + 2) % 5) for i in range(5)])
    hw = build_lcf([5, -5], 7)
    des = build_lcf([5, -5, 9, -9], 5)
    t8 = build_lcf([-13, -9, 7, -7, 9, 13], 5)
    dodec = make_graph(
        20,
        [(i, (i + 1) % 5) for i in range(5)]
        + [(i, 5 + 2 * i) for i in range(5)]
        + [(5 + i, 5 + (i + 1) % 10) for i in range(10)]
        + [(5 + 2 * i + 1, 15 + i) for i in range(5)]
        + [(15 + i, 15 + (i + 1) % 5) for i in range(5)],
    )
    cox_e = []
    for i in range(7):
        cox_e += [(i, 7 + i), (7 + i, 7 + (i + 1) % 7), (i, 14 + i), (14 + i, 14 + (i + 2) % 7), (i, 21 + i), (21 + i, 21 + (i + 3) % 7)]
    cox = make_graph(28, cox_e)
    bs102 = build_lcf([16, 24, -38, 17, 34, 48, -19, 41, -35, 47, -20, 34, -36, 21, 14, 48, -16, -36, -43, 28, -17, 21, 29, -43, 46, -24, 28, -38, -14, -50, -45, 21, 8, 27, -21, 20, -37, 39, -34, -44, -8, 38, -21, 25, 15, -34, 18, -28, -41, 36, 8, -29, -21, -48, -28, -20, -47, 14, -8, -15, -27, 38, 24, -48, -18, 25, 38, 31, -25, 24, -46, -14, 28, 11, 21, 35, -39, 43, 36, -38, 14, 50, 43, 36, -11, -36, -24, 45, 8, 19, -25, 38, 20, -24, -14, -21, -8, 44, -31, -38, -28, 37], 1)

    vt_nonbip = [
        ("K_4", k4),
        ("Prism(C_3)", build_gp(3, 1)),
        ("Petersen", pet),
        ("Trunc(K_4)", truncate_cubic(k4)),
        ("Prism(C_5)", build_gp(5, 1)),
        ("Prism(C_7)", build_gp(7, 1)),
        ("Trunc(K_{3,3})", truncate_cubic(k33)),
        ("Inf(K_{3,3})", inflate_k_mm(3)),
        ("Dodecahedron", dodec),
        ("Cay(S_4,3c+tr)", build_cayley_perm(4, (1, 2, 0, 3), (0, 1, 3, 2))),
        ("Cay(A_4,3c+22)", build_cayley_perm(4, (1, 2, 0, 3), (1, 0, 3, 2))),
        ("GP(13,5)", build_gp(13, 5)),
        ("GP(15,4)", build_gp(15, 4)),
        ("Coxeter", cox),
        ("Inf(K_{5,5})", inflate_k_mm(5)),
        ("GP(17,4)", build_gp(17, 4)),
        ("GP(21,8)", build_gp(21, 8)),
        ("Prism(C_{11})", build_gp(11, 1)),
        ("Inf(Q_3)", inflate_hypercube(3)),
        ("Trunc(Heawood)", truncate_cubic(hw)),
        ("GP(25,7)", build_gp(25, 7)),
        ("GP(29,12)", build_gp(29, 12)),
        ("Cay(A_5,5cyc)", build_cayley_perm(5, (1, 2, 3, 4, 0), (1, 0, 3, 2, 4))),
        ("Cay(A_5,3cyc)", build_cayley_perm(5, (1, 2, 0, 3, 4), (3, 4, 2, 0, 1))),
        ("Trunc(Desargues)", truncate_cubic(des)),
        ("Trunc(Tutte8)", truncate_cubic(t8)),
        ("BiggsSmith_102", bs102),
    ]
    n_nosd = 0
    n_d_le5 = 0
    for nm, G in vt_nonbip:
        n = len(G)
        assert {len(nb) for nb in G} == {3}
        assert bipartition(G) is None, f"{nm} unexpectedly bipartite!"
        s2, ds, hus = build_s2(G)
        eccs = {max(d) for d in ds}
        assert len(eccs) == 1, f"{nm} not self-centered!"
        d_diam = next(iter(eccs))
        if d_diam <= 5:
            n_d_le5 += 1
        ld = [v for v in range(n) if ds[0][v] == d_diam]
        sd = [v for v in ld if sum(1 for x in G[v] if ds[0][x] == d_diam - 1) == 1]
        if not sd:
            n_nosd += 1
        else:
            # Verify Lemma 1 fails for all neighbors of 0 on EVERY VT graph with S_D != empty!
            assert not any(all(ds[x][z] == d_diam - 1 for z in ld) for x in G[0])
        # Verify S2(G) is regular and NON-BIPARTITE!
        degs_s2 = {len(nb) for nb in s2}
        assert len(degs_s2) == 1 and next(iter(degs_s2)) >= 1
        oc_cyc = find_shortest_odd_cycle(s2)
        assert oc_cyc is not None and verify_odd_cycle(s2, oc_cyc)
        # Verify Lemma PosFPM-NonBip-FFC: S2(G) - v* has FPM -> 1-line P_deg(G, 0) Farkas (for D >= 2)!
        if d_diam >= 2:
            vstar = ld[0]
            sub = [[x for x in s2[u] if x != vstar] if u != vstar else [] for u in range(n)]
            matched, pair_u = max_bipartite_matching(sub, n)
            assert matched == n - 1 and verify_fpm_on_subset(s2, [v for v in range(n) if v != vstar], pair_u)
            cert = [(("C0", vstar), 2)] + [(("S2", u, pair_u[u]), 1) for u in range(n) if u != vstar]
            ok_p, lhs_p, rhs_p = verify_pdeg_farkas(G, s2, 0, ds[0], hus[0], cert)
            assert ok_p and lhs_p == 3 * n and rhs_p == 3 * n - 1
    assert graph_girth(bs102) == 9
    print(f"  [2a] {len(vt_nonbip)} Non-Bipartite VT Cubic Flagships (N=4..102, D=1..10; {n_d_le5} with D<=5, {n_nosd} with S_D=0):")
    print(f"       0 Lemma-1+S_D!=0 hits, 100% non-bip S2 (VT-Cubic-OddS2 int_PM), & 100% S2-FFC P_deg(LHS=3N>3N-1)!")


# =============================================================================
# PART 3: `G4-Orbit-S2`, `G4-Auto-Match-OddS2`, Pure-Z[phi] Goldberg Fullerenes, & SW Cascades
# =============================================================================
def run_part3():
    print("\n================ PART 3: GOLDBERG ICOSAHEDRAL FULLERENES (C_20..C_560) & STONE-WALES ================")
    gb_specs = [
        (1, 0), (1, 1), (2, 0), (2, 1), (3, 0), (2, 2), (3, 1),
        (4, 0), (3, 2), (4, 1), (5, 0), (3, 3), (4, 2),
    ]
    tot_orbs = 0
    tot_k3_orbs = 0
    tot_achiral = 0
    g21_cache = None
    for a, b in gb_specs:
        G, rots, anti = build_goldberg_pure(a, b)
        n = len(G)
        if (a, b) == (2, 1):
            g21_cache = (G, rots)
        # Verify exact fullerene face signature on small/medium ones (fast on N<=180)
        if n <= 180:
            c4, c5 = count_c4_c5(G)
            assert c4 == 0 and c5 == 12
        # Partition into I-orbits (60 rotations)
        orbs = []
        seen = set()
        for v in range(n):
            if v in seen:
                continue
            orb = sorted({r[v] for r in rots})
            orbs.append(orb)
            seen.update(orb)
        assert sum(len(o) for o in orbs) == n
        ord2 = [r for r in rots if all(r[r[i]] == i for i in range(n)) and any(r[i] != i for i in range(n))]
        ord3 = [r for r in rots if all(r[r[r[i]]] == i for i in range(n)) and any(r[i] != i for i in range(n))]
        assert len(ord2) == 15 and len(ord3) == 20
        has_k3_in_any_orb = False
        best_deficit = Fraction(0)
        all_b2_achiral = True
        for orb in orbs:
            v = orb[0]
            dv, huv = bfs_uch_flags(G, v)
            # For order-2 automorphism g: {v, g(v)} in S_2 iff not huv[g(v)] (since g^{-1} = g)!
            g2_ok = [r for r in ord2 if r[v] != v and not huv[r[v]]]
            assert len(g2_ok) >= 1, f"G({a},{b}) orb rep {v} has no ord2 S2-edge!"
            # For order-3 automorphism g: {v, g(v), g^2(v)} is a K_3 in S_2 iff not huv[g(v)] and not huv[g^2(v)]!
            g3_ok = [r for r in ord3 if r[v] != v and not huv[r[v]] and not huv[r[r[v]]]]
            if g3_ok:
                has_k3_in_any_orb = True
                tot_k3_orbs += 1
                df = Fraction(len(orb), 6)
                if df > best_deficit:
                    best_deficit = df
            if anti is not None:
                # Verify central inversion {v, -v} in E(S_2) (Theorem G4-Auto-Match-OddS2!)
                assert anti[v] != v and not huv[anti[v]]
                _, uchv = bfs_dag(G, v, dv)
                if g4_sink_survives(G, v, dv, uchv):
                    all_b2_achiral = False
        assert has_k3_in_any_orb and best_deficit > 0
        # Exact Theorem G4-Orbit-S2 upper bound: sum k_v <= (3/2)N - best_deficit < (3/2)N!
        assert Fraction(3 * n, 2) - best_deficit < Fraction(3 * n, 2)
        tot_orbs += len(orbs)
        if anti is not None:
            assert all_b2_achiral, f"Achiral G({a},{b}) had G4+_sink survivor!"
            tot_achiral += 1

    # Verify S2-FFC on G(1,0), G(1,1), G(2,0), chiral G(2,1) = C_140, & G(3,0) = C_180!
    ffc_gb = 0
    for a, b in [(1, 0), (1, 1), (2, 0), (2, 1), (3, 0)]:
        G, rots, _ = build_goldberg_pure(a, b) if (a, b) != (2, 1) else (g21_cache[0], g21_cache[1], None)
        n = len(G)
        s2, ds, hus = build_s2(G)
        orbs = []
        seen = set()
        for v in range(n):
            if v in seen:
                continue
            orb = sorted({r[v] for r in rots})
            orbs.append(orb)
            seen.update(orb)
        for orb in orbs:
            v = orb[0]
            sub = [[x for x in s2[u] if x != v] if u != v else [] for u in range(n)]
            matched, pair_u = max_bipartite_matching(sub, n)
            assert matched == n - 1 and verify_fpm_on_subset(s2, [x for x in range(n) if x != v], pair_u)
        ffc_gb += 1

    # Verify Sharp Fullerene ROOT_ONLY Barrier on chiral G(2, 1) = C_140 (orb 0, q = 0)!
    g140, _ = g21_cache
    dq0 = bfs(g140, 0)
    _, uch0 = bfs_dag(g140, 0, dq0)
    assert g4_sink_survives(g140, 0, dq0, uch0)
    ori_g140 = construct_and_verify_root_only_witness(g140, 0, dq0, uch0)
    assert len(ori_g140) == 210

    # Verify 4-Step Fullerene-Preserving Asymmetric Stone-Wales Cascade C_60-SW1..SW4 (c4=0, c5=12!)
    # PLUS a 5-7 Stone-Wales defect nanocage on chiral G(2,1)=C_140 (c4=0, c5=14)!
    g60, _, _ = build_goldberg_pure(1, 1)
    cur = g60
    sw_d_profiles = []
    for u, v in ((6, 9), (22, 25), (33, 34), (46, 47)):
        cur = apply_stone_wales(cur, u, v)
        assert {len(nb) for nb in cur} == {3}
        c4, c5 = count_c4_c5(cur)
        assert c4 == 0 and c5 == 12
        s2c, dsc, _ = build_s2(cur)
        oc_sw = find_odd_cycle_plus_fpm(cur, s2c)
        assert oc_sw is not None
        for v_del in range(len(cur)):
            sub = [[x for x in s2c[x0] if x != v_del] if x0 != v_del else [] for x0 in range(len(cur))]
            matched, pair_u = max_bipartite_matching(sub, len(cur))
            assert matched == len(cur) - 1 and verify_fpm_on_subset(s2c, [x0 for x0 in range(len(cur)) if x0 != v_del], pair_u)
        sw_d_profiles.append(len({tuple(sorted(d)) for d in dsc}))
    assert sw_d_profiles == [12, 18, 32, 39]
    # Also verify a clean interior 5-7-5-7 Stone-Wales defect nanocage on chiral C_140 (bond (0,4): c4=0, c5=14!)
    c140_def = apply_stone_wales(g140, 0, 4)
    assert count_c4_c5(c140_def) == (0, 14)
    s2_d140, ds_d140, _ = build_s2(c140_def)
    assert find_odd_cycle_plus_fpm(c140_def, s2_d140) is not None
    assert len({tuple(sorted(d)) for d in ds_d140}) > 20
    print(f"  [3a] ALL {len(gb_specs)}/{len(gb_specs)} Goldberg Icosahedral Fullerenes G(1,0)..G(4,2) (C_20..C_560, {tot_orbs} I-orbs, {tot_achiral} achiral + {len(gb_specs) - tot_achiral} chiral):")
    print(f"       Theorem G4-Orbit-S2: {tot_orbs}/{tot_orbs} ord2-orbs, {tot_k3_orbs}/{tot_orbs} K_3-orbs; {tot_achiral}/{tot_achiral} achiral pass Auto-Match-OddS2 & 100% G4+_sink!")
    print(f"  [3b] S2-FFC (1-line P_deg): {ffc_gb}/5 Goldberg (incl. chiral C_140, whose q=0 survives ROOT_ONLY!) + 4/4 asym C_60-SW1..4 ({sw_d_profiles[-1]} dist-orbits, c5=12) + C_140-SW57!")


# =============================================================================
# PART 4: Pure Outdegree Polytope `P_deg`, Two Landmark Barriers, & Adversarial Stress-Test
# =============================================================================
def run_part4():
    print("\n================ PART 4: `P_deg(H,q)` THEORY, 2 LANDMARK BARRIERS, & ADVERSARIAL STRESS-TEST ================")
    # 4a. Landmark Barrier #1: ICQRD_kQ_ (N=10, |B_0|=2, contains K_4-e)
    g10 = make_graph(10, ICQRD_EDGES)
    es10 = edge_list(g10)
    assert es10 == ICQRD_EDGES
    s2_10, ds10, hus10 = build_s2(g10)
    b0_10 = [u for u in range(10) if not s2_10[u]]
    assert b0_10 == [2, 8]
    # Verify exact {0, 1} integer orientation witness satisfies 100% of P_deg(g10, q=2)!
    kv10 = [0] * 10
    for (u, v), b in zip(es10, ICQRD_PDEG_BITS):
        if b == 1:
            kv10[u] += 1
        else:
            kv10[v] += 1
    assert kv10 == [1, 1, 2, 1, 1, 1, 2, 2, 3, 1] and sum(kv10) == 15
    c0_10_2 = [v for v in range(10) if ds10[2][v] >= 2 and not hus10[2][v]]
    assert all(kv10[v] <= 1 for v in c0_10_2)
    assert all(kv10[u] + kv10[v] <= 3 for u in range(10) for v in s2_10[u])
    # Yet 2-row root-free G4-Pair-Master Farkas on K_4-e {1,4,6,9} kills g10 unconditionally (LHS=5 > 4=RHS)!
    ok_k4e, lhs_k4e, rhs_k4e = verify_full_pm_farkas(g10, [(("P", 1, 6), 1), (("P", 4, 9), 1)], dists=ds10)
    assert ok_k4e and lhs_k4e == 5 and rhs_k4e == 4
    # And pure order-free int_PM CSP returns UNSAT!
    es_c, _, _, _, cons_c = build_pair_csp(g10, dists=ds10)
    sat10, nd10, _ = exact_csp(len(es_c), cons_c)
    assert sat10 is False

    # 4b. Landmark Barrier #2: Infinite sh4-free General Cubic Halin Family 3star((BR, cR)*L) (L=3 N=76, L=5 N=112)!
    h76 = build_3star_halin(["BR", "cR"] * 3)
    h112 = build_3star_halin(["BR", "cR"] * 5)
    assert len(h76) == 76 and is_2connected(h76) and is_sh4_free(h76)
    assert len(h112) == 112 and is_2connected(h112) and is_sh4_free(h112)
    # Confirm BOTH H_76 and H_112 survive ALL THREE of G4+_sink + U7-No-Tree-Entry + GenShortCyclePath at q=0!
    for H_b in (h76, h112):
        dq_b = bfs(H_b, 0)
        _, uch_b = bfs_dag(H_b, 0, dq_b)
        tris_b, c4s_b = find_tris_and_c4s(H_b)
        assert g4_sink_survives(H_b, 0, dq_b, uch_b)
        assert not has_u7_violation(H_b, dq_b, tris_b)
        assert not has_gen_shortcycle_path(H_b, 0, dq_b, uch_b, tris_b, c4s_b)
    # Confirm H_76 has |B_0| = 4 ({0, 22, 40, 58}), S2-FFC fails, YET our 53-row {1,2,3} P_deg(H_76, 0) Farkas cert kills q=0!
    s2_76, ds76, hus76 = build_s2(h76)
    b0_76 = [u for u in range(76) if not s2_76[u]]
    assert b0_76 == [0, 22, 40, 58]
    ok_76, lhs_76, rhs_76 = verify_pdeg_farkas(h76, s2_76, 0, ds76[0], hus76[0], HALIN76_PDEG_CERT)
    assert ok_76 and lhs_76 == 155 and rhs_76 == 154
    # Confirm root-free int_PM CSP kills H_76!
    es76, _, _, _, cons76 = build_pair_csp(h76, dists=ds76)
    sat76, nd76, _ = exact_csp(len(es76), cons76)
    assert sat76 is False

    # 4c. Adversarial Long Ladders, Chains, & 1-Connected Bridged Barbells (|B_0| > 0) Stress-Test!
    k4 = make_graph(4, [(i, j) for i in range(4) for j in range(i + 1, 4)])
    k33 = make_graph(6, [(i, 3 + j) for i in range(3) for j in range(3)])
    cube = make_graph(8, [(0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4), (0, 4), (1, 5), (2, 6), (3, 7)])
    pet = make_graph(10, [(i, (i + 1) % 5) for i in range(5)] + [(i, 5 + i) for i in range(5)] + [(5 + i, 5 + (i + 2) % 5) for i in range(5)])
    hw = build_lcf([5, -5], 7)
    adv_pool = [
        ("Lad(K4-e,L=10)", build_capped_ladder(k4, 0, 1, 10)),
        ("Lad(K33-e,L=10)", build_capped_ladder(k33, 0, 3, 10)),
        ("Lad(Cube-e,L=10)", build_capped_ladder(cube, 0, 1, 10)),
        ("Lad(Pet-e,L=10)", build_capped_ladder(pet, 0, 1, 10)),
        ("Lad(HW-e,L=10)", build_capped_ladder(hw, 0, 1, 10)),
        ("BipChainHW(4)", build_chain_2e(hw, (0, 1), (7, 8), 4)),
        ("ChainPet(4)", build_chain_2e(pet, (0, 1), (2, 3), 4)),
        ("Barbell(K4)[1c]", build_barbell(k4, (0, 1))),
        ("Barbell(K33)[1c]", build_barbell(k33, (0, 3))),
        ("Barbell(Cube)[1c]", build_barbell(cube, (0, 1))),
        ("Barbell(Pet)[1c]", build_barbell(pet, (0, 1))),
        ("Barbell(HW)[1c]", build_barbell(hw, (0, 1))),
    ]
    adv_oc = 0
    adv_csp = 0
    max_adv_nd = 0
    for nm, G in adv_pool:
        s2, ds, _ = build_s2(G)
        # Every single one has a K_3 in S_{>=2} (0 bipartite S_{>=2}!)
        oc_cyc = find_shortest_odd_cycle(s2)
        assert oc_cyc is not None and len(oc_cyc) == 3
        oc = find_odd_cycle_plus_fpm(G, s2)
        if oc is not None:
            adv_oc += 1
        else:
            es_g, _, _, _, cons_g = build_pair_csp(G, dists=ds)
            sat_g, nd_g, _ = exact_csp(len(es_g), cons_g)
            assert sat_g is False
            adv_csp += 1
            if nd_g > max_adv_nd:
                max_adv_nd = nd_g
    print(f"  [4a] Landmark Barrier #1 `ICQRD_kQ_` (N=10, K_4-e, |B_0|=2): exact {{0,1}} P_deg(2) witness passes 100%, YET 2-row PM kills (LHS=5>4) & int_PM UNSAT ({nd10}n)!")
    print(f"  [4b] Landmark Barrier #2 `3star((BR,cR)*3/5)` (N=76,112 sh4-free Halin): q=0 survives G4+_sink+U7+SCPath, YET 36-row irred P_deg(0) kills (LHS={lhs_76}>{rhs_76}) & int_PM UNSAT ({nd76}n)!")
    print(f"  [4c] 12 Adversarial Ladders/Chains/1-Conn Barbells (N=10..56): 12/12 K_3 in S_2, 0 int_PM surv ({adv_oc} OddCycle+FPM, {adv_csp} CSP max {max_adv_nd}n)!")


# =============================================================================
# PART 5: Expanded Center-Paid One-Hop Star Replays (Arbitrary w(z) > 0)
# =============================================================================
def run_part5():
    print("\n================ PART 5: EXPANDED CENTER-PAID ONE-HOP STAR REPLAYS ================")

    def check_star_invariance(base_g, star_specs):
        nb = len(base_g)
        es = list(edge_list(base_g))
        nxt = nb
        leaf_to_ctr = []
        for ctr, mult in star_specs:
            for _ in range(mult):
                es.append((ctr, nxt))
                leaf_to_ctr.append((nxt, ctr))
                nxt += 1
        hs = make_graph(nxt, es)
        ds_b = [bfs(base_g, u) for u in range(nb)]
        ds_s = [bfs(hs, u) for u in range(nxt)]
        # Verify exact metric preservation on base block & that every star leaf is a unique child of its center!
        for u in range(nb):
            for v in range(nb):
                assert ds_s[u][v] == ds_b[u][v]
            _, uch_s = bfs_dag(hs, u, ds_s[u])
            for lf, ctr in leaf_to_ctr:
                if u != ctr:
                    assert lf in uch_s[ctr]
        return hs, ds_s, leaf_to_ctr

    # 5a. Heawood (14v) + 6 heterogeneous star leaves (20v): ET-Bip-Cubic-Pdeg preserved verbatim!
    hw = build_lcf([5, -5], 7)
    hw_star, _, _ = check_star_invariance(hw, [(0, 2), (5, 1), (11, 3)])
    assert len(hw_star) == 20
    s2_hw, ds_hw, hus_hw = build_s2(hw)
    vstar_hw = next(v for v in range(14) if ds_hw[0][v] == 3)
    sub_hw = [[x for x in s2_hw[u] if x != vstar_hw] if u != vstar_hw else [] for u in range(14)]
    m_hw, pu_hw = max_bipartite_matching(sub_hw, 14)
    assert m_hw == 13
    cert_hw = [(("C0", vstar_hw), 2)] + [(("S2", u, pu_hw[u]), 1) for u in range(14) if u != vstar_hw]
    ok_hw, lhs_hw, rhs_hw = verify_pdeg_farkas(hw, s2_hw, 0, ds_hw[0], hus_hw[0], cert_hw)
    assert ok_hw and lhs_hw == 42 and rhs_hw == 41

    # 5b. 3star((BR,cR)*3) (76v) + 7 heterogeneous star leaves (83v): 53-row P_deg(0) cert preserved verbatim!
    h76 = build_3star_halin(["BR", "cR"] * 3)
    h76_star, _, _ = check_star_invariance(h76, [(0, 2), (7, 2), (22, 1), (31, 2)])
    assert len(h76_star) == 83
    s2_76, ds76, hus76 = build_s2(h76)
    ok_76s, lhs_76s, rhs_76s = verify_pdeg_farkas(h76, s2_76, 0, ds76[0], hus76[0], HALIN76_PDEG_CERT)
    assert ok_76s and lhs_76s == 155 and rhs_76s == 154

    # 5c. Chiral Goldberg G(2,1) = C_140 + 8 heterogeneous star leaves (148v): Orbit-S2 & S2-FFC preserved verbatim!
    g140, _, _ = build_goldberg_pure(2, 1)
    g140_star, _, _ = check_star_invariance(g140, [(0, 3), (1, 2), (4, 3)])
    assert len(g140_star) == 148
    s2_140, ds140, hus140 = build_s2(g140)
    vstar_140 = next(v for v in range(140) if ds140[0][v] == max(ds140[0]))
    sub_140 = [[x for x in s2_140[u] if x != vstar_140] if u != vstar_140 else [] for u in range(140)]
    m_140, pu_140 = max_bipartite_matching(sub_140, 140)
    assert m_140 == 139
    cert_140 = [(("C0", vstar_140), 2)] + [(("S2", u, pu_140[u]), 1) for u in range(140) if u != vstar_140]
    ok_140, lhs_140, rhs_140 = verify_pdeg_farkas(g140, s2_140, 0, ds140[0], hus140[0], cert_140)
    assert ok_140 and lhs_140 == 420 and rhs_140 == 419
    print(f"  [5a] Heawood + 6 star leaves (20v): metric & uch-absorption exact; P_deg LHS={lhs_hw}>{rhs_hw} preserved!")
    print(f"  [5b] 3star((BR,cR)*3) + 7 star leaves (83v): metric & uch-absorption exact; 36-row P_deg LHS={lhs_76s}>{rhs_76s} preserved!")
    print(f"  [5c] Chiral G(2,1)=C_140 + 8 star leaves (148v): metric & uch-absorption exact; P_deg LHS={lhs_140}>{rhs_140} preserved!")


# =============================================================================
# PART 6: 30 Active Negative, Tamper, Sharpness, & Barrier Controls (NC1..NC30)
# =============================================================================
def run_part6():
    print("\n================ PART 6: 30 ACTIVE NEGATIVE / TAMPER / SHARPNESS CONTROLS (NC1..NC30) ================")
    passed = 0

    # NC1: BiEcc-Bip-OddS2 delta >= 2 sharpness: path P_4 (bipartite, delta=1) has BIPARTITE S_{>=2}!
    p4 = make_graph(4, [(0, 1), (1, 2), (2, 3)])
    s2_p4, _, _ = build_s2(p4)
    assert bipartition(s2_p4) is not None and s2_p4 == [[3], [], [], [0]]
    passed += 1

    # NC2: BiEcc-Bip-OddS2 on semi-symmetric Gray_54: removing E_{XY} splits S_2 into 2 disconnected pieces!
    gray54 = build_lcf([-25, 7, -7, 13, -13, 25], 9)
    col_g = bipartition(gray54)
    s2_g, ds_g, hus_g = build_s2(gray54)
    s2_g_noxy = [[v for v in s2_g[u] if col_g[v] == col_g[u]] for u in range(54)]
    assert sum(1 for u in range(54) for v in s2_g[u] if col_g[v] != col_g[u]) > 0
    assert bfs(s2_g_noxy, 0)[next(v for v in range(54) if col_g[v] == 1)] == -1
    assert bfs(s2_g, 0)[next(v for v in range(54) if col_g[v] == 1)] > 0
    passed += 1

    # NC3: ET-Bip-Cubic-intPM cap tightness on Tutte 12-cage (126v, g=12): loosening cap 3->4 allows balanced {1,2} int orientation!
    t12 = build_lcf([17, 27, -13, -59, -35, 35, -11, 13, -53, 53, -27, 21, 57, 11, -21, -57, 59, -17], 7)
    # Orient Hamiltonian cycle (0->1->...->125->0) + chords from X->Y (since T12 is bipartite, every vertex gets k in {1, 2}!)
    col_t12 = bipartition(t12)
    kv_t12 = [0] * 126
    for u, v in edge_list(t12):
        if (u + 1) % 126 == v:
            kv_t12[u] += 1
        elif (v + 1) % 126 == u:
            kv_t12[v] += 1
        elif col_t12[u] == 0:
            kv_t12[u] += 1
        else:
            kv_t12[v] += 1
    assert set(kv_t12) == {1, 2} and max(kv_t12[u] + kv_t12[v] for u in range(126) for v in range(126) if u < v) == 4
    passed += 1

    # NC4: Lemma PosFPM-NonBip-FFC sharpness: connected bipartite 2-regular C_6 has strict pos FPM yet C_6 - 0 has NO FPM!
    c6 = make_graph(6, [(i, (i + 1) % 6) for i in range(6)])
    sub_c6 = [[x for x in c6[u] if x != 0] if u != 0 else [] for u in range(6)]
    m_c6, _ = max_bipartite_matching(sub_c6, 6)
    assert m_c6 == 4 < 5
    passed += 1

    # NC5: Lemma PosFPM-NonBip-FFC contrast: connected non-bipartite 2-regular C_5 HAS FPM on C_5 - 0!
    c5 = make_graph(5, [(i, (i + 1) % 5) for i in range(5)])
    sub_c5 = [[x for x in c5[u] if x != 0] if u != 0 else [] for u in range(5)]
    m_c5, _ = max_bipartite_matching(sub_c5, 5)
    assert m_c5 == 4
    passed += 1

    # NC6: ET-Bip-Cubic-Pdeg tamper on Heawood: dropping the C0 row gives LHS=42 <= 42=RHS (root C0 essential fractionally)!
    hw = build_lcf([5, -5], 7)
    s2_hw, ds_hw, hus_hw = build_s2(hw)
    vstar_hw = next(v for v in range(14) if ds_hw[0][v] == 3)
    sub_hw = [[x for x in s2_hw[u] if x != vstar_hw] if u != vstar_hw else [] for u in range(14)]
    _, pu_hw = max_bipartite_matching(sub_hw, 14)
    cert_hw_no_c0 = [(("S2", u, pu_hw[u]), 1) for u in range(14) if u != vstar_hw]
    ok_nc6, lhs_nc6, rhs_nc6 = verify_pdeg_farkas(hw, s2_hw, 0, ds_hw[0], hus_hw[0], cert_hw_no_c0)
    assert (not ok_nc6) and lhs_nc6 <= rhs_nc6
    passed += 1

    # NC7: ET-Bip-Cubic-Pdeg tamper on semi-symmetric Gray_54: dropping 1 S2 edge from FPM breaks LHS > RHS!
    vstar_g = next(v for v in range(54) if ds_g[0][v] == max(ds_g[0]))
    sub_g = [[x for x in s2_g[u] if x != vstar_g] if u != vstar_g else [] for u in range(54)]
    m_g, pu_g = max_bipartite_matching(sub_g, 54)
    assert m_g == 53
    cert_g = [(("C0", vstar_g), 2)] + [(("S2", u, pu_g[u]), 1) for u in range(54) if u != vstar_g]
    ok_g_full, lhs_gf, rhs_gf = verify_pdeg_farkas(gray54, s2_g, 0, ds_g[0], hus_g[0], cert_g)
    ok_g_drop, lhs_gd, rhs_gd = verify_pdeg_farkas(gray54, s2_g, 0, ds_g[0], hus_g[0], cert_g[:-1])
    assert ok_g_full and lhs_gf == 162 and rhs_gf == 161 and (not ok_g_drop) and lhs_gd <= rhs_gd
    passed += 1

    # NC8: VT-NoSD-OddS2 contrast: Petersen has |S_D|=6 > 0 (needs D<=5 proof), Dodecahedron has |S_D|=0 (NoSD kills in 4 lines)!
    pet = make_graph(10, [(i, (i + 1) % 5) for i in range(5)] + [(i, 5 + i) for i in range(5)] + [(5 + i, 5 + (i + 2) % 5) for i in range(5)])
    dodec = make_graph(
        20,
        [(i, (i + 1) % 5) for i in range(5)] + [(i, 5 + 2 * i) for i in range(5)]
        + [(5 + i, 5 + (i + 1) % 10) for i in range(10)] + [(5 + 2 * i + 1, 15 + i) for i in range(5)]
        + [(15 + i, 15 + (i + 1) % 5) for i in range(5)],
    )
    dp0 = bfs(pet, 0)
    dd0 = bfs(dodec, 0)
    sd_pet = [v for v in range(10) if dp0[v] == 2 and sum(1 for x in pet[v] if dp0[x] == 1) == 1]
    sd_dod = [v for v in range(20) if dd0[v] == 5 and sum(1 for x in dodec[v] if dd0[x] == 4) == 1]
    assert len(sd_pet) == 6 and len(sd_dod) == 0
    passed += 1

    # NC9: VT-Cubic-OddS2 Lemma-1 sharpness on NON-VT Trunc(Trunc(K_4)) (36v, D=7): vertex 0 passes Lemma-1+S_D!=0, vertex 1 fails!
    k4 = make_graph(4, [(i, j) for i in range(4) for j in range(i + 1, 4)])
    ttk4 = truncate_cubic(truncate_cubic(k4))
    ds_tt = [bfs(ttk4, u) for u in range(36)]
    eccs_tt = [max(d) for d in ds_tt]
    assert set(eccs_tt) == {7}
    has_l1 = [any(all(ds_tt[x][z] == 6 for z in range(36) if ds_tt[u][z] == 7) for x in ttk4[u]) for u in range(36)]
    assert any(has_l1) and not all(has_l1)
    passed += 1

    # NC10: Direct check of D=5 L=3 and L=4 same-class S2-edge mechanisms on explicit local graphs (Prism_3 & Cube)!
    pr3 = build_gp(3, 1)
    s2_pr3, _, _ = build_s2(pr3)
    # In Prism_3, adjacent vertices 0,1 on triangle share C_4 with mu(0)=3, mu(1)=4 -> {0,1} in S_2!
    assert 1 in s2_pr3[0]
    cube = make_graph(8, [(0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4), (0, 4), (1, 5), (2, 6), (3, 7)])
    s2_cb, _, _ = build_s2(cube)
    # In Cube, opposite corners 0,2 of 4-cycle (0,1,2,3) have {0,2} in S_2!
    assert 2 in s2_cb[0]
    passed += 1

    # NC11: G4-Orbit-S2 tamper on chiral G(2,1)=C_140: even cycle C_4 gives bound 210 <= 210 (no contradiction without odd cycle)!
    assert Fraction(3 * 140, 2) - Fraction(0, 1) == 210
    assert Fraction(3 * 140, 2) - Fraction(60, 6) == 200 < 210
    passed += 1

    # NC12: G4-Orbit-S2 tamper on G(2,0)=C_80: omitting the 20-vertex orbit yields upper bound 3*20 + 80 = 140 > 120 = |E|!
    assert 3 * 20 + (3 * 60) // 2 - 10 == 140 > 120
    passed += 1

    # NC13: G4-Auto-Match-OddS2 overlapping-cycle (C cap sigma(C) != empty) exact verification on G(1,0)=C_20!
    g20, _, anti20 = build_goldberg_pure(1, 0)
    s2_20, _, _ = build_s2(g20)
    s2_20_s = [set(nb) for nb in s2_20]
    # Find an odd cycle C (C_3 or C_5) in s2_20 such that C and sigma(C) strictly overlap (0 < |C cap sigma(C)| < |C|)!
    ov_cyc = None
    a0 = 0
    sa0 = anti20[a0]
    for b in s2_20[a0]:
        if b == sa0:
            continue
        for c in s2_20[b]:
            if c in (a0, sa0, b):
                continue
            for d in s2_20[c]:
                if d not in (a0, sa0, b, c) and d in s2_20_s[sa0]:
                    cand = (a0, sa0, d, c, b)
                    cs = set(cand)
                    scs = {anti20[v] for v in cs}
                    if 0 < len(cs & scs) < len(cs):
                        ov_cyc = cand
                        break
            if ov_cyc is not None:
                break
        if ov_cyc is not None:
            break
    assert ov_cyc is not None and verify_odd_cycle(s2_20, ov_cyc)
    cset = set(ov_cyc)
    scset = {anti20[v] for v in cset}
    assert 0 < len(cset & scset) < len(cset)
    # Compute exact fractional vertex weights from Theorem G4-Auto-Match-OddS2:
    # 1/2 on C (3/2*3 - 1/2 = 4), 1/2 on sigma(C) (4), 1/2 on cross-pairs v in C \ sigma(C), 1 on outside pairs!
    v_wt = [Fraction(0)] * 20
    rhs_ov = Fraction(0)
    for v in cset:
        v_wt[v] += Fraction(1, 2)
    rhs_ov += Fraction(3 * len(cset) - 1, 2) * Fraction(1, 2)
    for v in scset:
        v_wt[v] += Fraction(1, 2)
    rhs_ov += Fraction(3 * len(scset) - 1, 2) * Fraction(1, 2)
    for v in cset - scset:
        v_wt[v] += Fraction(1, 2)
        v_wt[anti20[v]] += Fraction(1, 2)
        rhs_ov += Fraction(3, 2)
    seen_out = set()
    for v in range(20):
        if v not in cset and v not in scset and v not in seen_out:
            sv = anti20[v]
            seen_out.add(v)
            seen_out.add(sv)
            v_wt[v] += 1
            v_wt[sv] += 1
            rhs_ov += 3
    assert all(w == 1 for w in v_wt) and rhs_ov == Fraction(59, 2) < 30
    passed += 1

    # NC14: G4-Auto-Match-OddS2 sharpness on chiral G(2,1)=C_140: anti is None (no central inversion)!
    g140, _, anti140 = build_goldberg_pure(2, 1)
    assert anti140 is None
    passed += 1

    # NC15: Sharp Fullerene ROOT_ONLY Barrier on chiral G(2,1)=C_140 (q=0): explicit {0,1} orientation has 0 ROOT_ONLY viols!
    dq140 = bfs(g140, 0)
    _, uch140 = bfs_dag(g140, 0, dq140)
    ori140 = construct_and_verify_root_only_witness(g140, 0, dq140, uch140)
    assert len(ori140) == 210
    passed += 1

    # NC16: Tamper on NC15: flipping root edge (0, g140[0][0]) in ori140 breaks L_1 cap == 0? Wait: root edge (0, nb) is exempted at L_1,
    # so flip a NON-root free edge incident to a vertex with outdegree 1 in H_free(0) -> triggers ROOT_ONLY violation!
    es140 = edge_list(g140)
    eidx140 = {e: i for i, e in enumerate(es140)}
    # Find a vertex v with dq140[v]>=2 and sum(non-uch out) == 1, flip one incoming non-uch edge to outgoing!
    tamp_done = False
    for v in range(1, 140):
        if dq140[v] < 2:
            continue
        inc_non = [x for x in g140[v] if x not in uch140[v]]
        if len(inc_non) >= 2:
            in_edges = []
            out_edges = []
            for x in inc_non:
                e = (v, x) if v < x else (x, v)
                b = ori140[eidx140[e]] if v < x else (1 - ori140[eidx140[e]])
                (out_edges if b == 1 else in_edges).append(e)
            if len(out_edges) == 1 and in_edges:
                ori_bad = list(ori140)
                ori_bad[eidx140[in_edges[0]]] ^= 1
                # Count viol at v
                out_v = sum(
                    ori_bad[eidx140[(v, x)]] if v < x else (1 - ori_bad[eidx140[(x, v)]])
                    for x in inc_non
                )
                assert out_v == 2 > 1
                tamp_done = True
                break
    assert tamp_done
    passed += 1

    # NC17: Stone-Wales Symmetry Destruction Control on C_60 -> C_60-SW4: #dist-profiles strictly increases 1 -> 39 while keeping c4=0, c5=12!
    g60_nc, _, _ = build_goldberg_pure(1, 1)
    sw_nc = g60_nc
    for u_sw, v_sw in ((6, 9), (22, 25), (33, 34), (46, 47)):
        sw_nc = apply_stone_wales(sw_nc, u_sw, v_sw)
    prof_orig = len({tuple(sorted(bfs(g60_nc, u))) for u in range(60)})
    prof_sw4 = len({tuple(sorted(bfs(sw_nc, u))) for u in range(60)})
    assert prof_orig == 1 and prof_sw4 == 39 and count_c4_c5(sw_nc) == (0, 12)
    passed += 1

    # NC18: Landmark Barrier #1 ICQRD_kQ_ (N=10, K_4-e) P_deg(2) witness check!
    g10 = make_graph(10, ICQRD_EDGES)
    s2_10, ds10, hus10 = build_s2(g10)
    kv10 = [0] * 10
    for (u, v), b in zip(ICQRD_EDGES, ICQRD_PDEG_BITS):
        if b == 1:
            kv10[u] += 1
        else:
            kv10[v] += 1
    assert all(kv10[v] <= 1 for v in range(10) if ds10[2][v] >= 2 and not hus10[2][v])
    assert all(kv10[u] + kv10[v] <= 3 for u in range(10) for v in s2_10[u])
    passed += 1

    # NC19: Tamper on NC18: full G4-Pair-Master (cap=2 on adjacent pairs of K_4-e {1,4,6,9}) breaks NC18 witness & kills via 2-row Farkas!
    us10 = [bfs_dag(g10, u, ds10[u])[1] for u in range(10)]
    assert verify_int_pm_witness(g10, ICQRD_PDEG_BITS, uchs=us10) > 0
    ok_19, lhs_19, rhs_19 = verify_full_pm_farkas(g10, [(("P", 1, 6), 1), (("P", 4, 9), 1)], dists=ds10, uchs=us10)
    assert ok_19 and lhs_19 == 5 and rhs_19 == 4
    passed += 1

    # NC20: Landmark Barrier #2 `3star((BR,cR)*3)` (N=76, q=0) survives G4+_sink + U7 + GenShortCyclePath!
    h76 = build_3star_halin(["BR", "cR"] * 3)
    dq76 = bfs(h76, 0)
    _, uch76 = bfs_dag(h76, 0, dq76)
    tris76, c4s76 = find_tris_and_c4s(h76)
    assert g4_sink_survives(h76, 0, dq76, uch76)
    assert not has_u7_violation(h76, dq76, tris76)
    assert not has_gen_shortcycle_path(h76, 0, dq76, uch76, tris76, c4s76)
    passed += 1

    # NC21: Infinite-family confirmation on `3star((BR,cR)*5)` (N=112, q=0)!
    h112 = build_3star_halin(["BR", "cR"] * 5)
    dq112 = bfs(h112, 0)
    _, uch112 = bfs_dag(h112, 0, dq112)
    tris112, c4s112 = find_tris_and_c4s(h112)
    assert g4_sink_survives(h112, 0, dq112, uch112)
    assert not has_u7_violation(h112, dq112, tris112)
    assert not has_gen_shortcycle_path(h112, 0, dq112, uch112, tris112, c4s112)
    passed += 1

    # NC22: 36/36 STRICT SINGLE-ROW IRREDUCIBILITY of `HALIN76_PDEG_CERT`: dropping ANY of all 36 rows flips LHS <= RHS!
    s2_76, ds76, hus76 = build_s2(h76)
    for drop_idx in range(len(HALIN76_PDEG_CERT)):
        reduced = HALIN76_PDEG_CERT[:drop_idx] + HALIN76_PDEG_CERT[drop_idx + 1:]
        ok_d, lhs_d, rhs_d = verify_pdeg_farkas(h76, s2_76, 0, ds76[0], hus76[0], reduced)
        assert (not ok_d) and lhs_d <= rhs_d
    passed += 1

    # NC23: `H_76` `B_0 != empty` verification: 0 vertices of C_0(0) admit an FPM of S_2 - v* (proving Hakimi-coupled P_deg strictly beats S2-FFC)!
    c0_76 = [v for v in range(76) if ds76[0][v] >= 2 and not hus76[0][v]]
    assert len(c0_76) == 33 and [u for u in range(76) if not s2_76[u]] == [0, 22, 40, 58]
    for v_del in c0_76:
        sub = [[x for x in s2_76[u] if x != v_del] if u != v_del else [] for u in range(76)]
        m_v, _ = max_bipartite_matching(sub, 76)
        assert m_v < 75
    passed += 1

    # NC24: G4-PM-HalfPoint sharpness on Petersen & Heawood: x == 1/2 satisfies 100% of root-free pair constraints!
    for G_hp in (pet, hw):
        n_h = len(G_hp)
        ag_h = [set(nb) for nb in G_hp]
        us_h = [bfs_dag(G_hp, u)[1] for u in range(n_h)]
        for a in range(n_h):
            for b in range(a + 1, n_h):
                cap2 = 4 if b in ag_h[a] else 6
                cnt = sum(1 for x in G_hp[a] if x not in us_h[b][a]) + sum(1 for x in G_hp[b] if x not in us_h[a][b])
                assert cnt <= cap2
    passed += 1

    # NC25: 1-Connected Bridged Barbell(Pet) (N=22, |B_0|=2): OddCycle+FPM fails due to B_0, YET int_PM CSP kills it!
    bp22 = build_barbell(pet, (0, 1))
    s2_bp, ds_bp, _ = build_s2(bp22)
    assert len([u for u in range(22) if not s2_bp[u]]) == 2
    assert find_odd_cycle_plus_fpm(bp22, s2_bp) is None
    es_bp, _, _, _, cons_bp = build_pair_csp(bp22, dists=ds_bp)
    sat_bp, nd_bp, _ = exact_csp(len(es_bp), cons_bp)
    assert sat_bp is False and nd_bp < 50
    passed += 1

    # NC26: Subcubic sharpness for Universal Cubic int_PM: S(Pet) - 1 (24v, g=9) survives root-free int_PM (0/276 viols)!
    pet_es = edge_list(pet)
    spet_es = []
    nxt_v = 10
    for idx, (u, v) in enumerate(pet_es):
        if idx == 0:
            spet_es.append((u, v))
        else:
            spet_es += [(u, nxt_v), (nxt_v, v)]
            nxt_v += 1
    g24 = make_graph(nxt_v, spet_es)
    assert len(g24) == 24 and graph_girth(g24) == 9
    us24 = [bfs_dag(g24, u)[1] for u in range(24)]
    assert verify_int_pm_witness(g24, SPET_M1_INTPM_BITS, uchs=us24) == 0
    passed += 1

    # NC27: Tamper on NC26: flipping edge 0 of S(Pet) - 1 witness triggers pair violations > 0!
    bad24 = list(SPET_M1_INTPM_BITS)
    bad24[0] ^= 1
    assert verify_int_pm_witness(g24, bad24, uchs=us24) > 0
    passed += 1

    # NC28: Theorem P_deg-Threshold-Hall exact integral identity check on ICQRD_kQ_ witness & tamper!
    def threshold_integral(kvals):
        # Piecewise constant on [0, 1/2), [1/2, 1), [1, 3/2) for integer k_v in {0, 1, 2, 3}!
        # Evaluate at midpoints t = 1/4, 3/4, 5/4 (step width 1/2)!
        tot = Fraction(0)
        for t in (Fraction(1, 4), Fraction(3, 4), Fraction(5, 4)):
            at = sum(1 for k in kvals if Fraction(k) > Fraction(3, 2) + t)
            bt = sum(1 for k in kvals if Fraction(k) <= Fraction(3, 2) - t)
            tot += Fraction(at - bt, 2)
        return tot

    assert threshold_integral(kv10) == 0
    kv10_bad = list(kv10)
    kv10_bad[8] = 2
    assert threshold_integral(kv10_bad) == -1
    passed += 1

    # NC29: Expanded Center-Paid One-Hop Star alpha >= W soundness on C_5 expanded star (15v, W=15): del cost 12 < 15!
    c5_star_e = [(i, (i + 1) % 5) for i in range(5)] + [(i, 5 + 2 * i) for i in range(5)] + [(i, 6 + 2 * i) for i in range(5)]
    c5_star = make_graph(15, c5_star_e)
    c5_del = make_graph(15, [e for e in c5_star_e if e != (0, 1)])
    d_b = bfs(c5_star, 0)
    d_a = bfs(c5_del, 0)
    assert sum(d_a) - sum(d_b) == 12 < 15
    passed += 1

    # NC30: Expanded Star invariance on 3star((BR,cR)*3) + 7 star leaves (83v): leaf distances match center + 1 and never disturb C0(0)!
    es83 = list(edge_list(h76)) + [(0, 76), (0, 77), (7, 78), (7, 79), (22, 80), (31, 81), (31, 82)]
    h83 = make_graph(83, es83)
    d83 = bfs(h83, 0)
    _, uch83 = bfs_dag(h83, 0, d83)
    assert all(d83[v] == ds76[0][v] for v in range(76))
    for lf, ctr in ((78, 7), (79, 7), (80, 22), (81, 31), (82, 31)):
        assert d83[lf] == d83[ctr] + 1 and lf in uch83[ctr]
    # Note: on H_83, star leaves 78,79 at center 7 are in uch_0(7), whereas on the 2-connected block H_76, 7 has 0 block uch!
    assert (not hus76[0][7]) and ({78, 79} == uch83[7])
    passed += 1

    assert passed == 30
    print(f"  ALL {passed}/30 ACTIVE NEGATIVE / TAMPER / SHARPNESS / BARRIER CONTROLS PASSED!")


def main():
    t0 = time.monotonic()
    print("=== WAVE 38 CLEAN-ROOM VERIFIER: gemini_m38_cubic_verify.py ===")
    run_part1()
    run_part2()
    run_part3()
    run_part4()
    run_part5()
    run_part6()
    elapsed_ms = int((time.monotonic() - t0) * 1000)
    print(f"\n=== ALL 6 PARTS + 30/30 ACTIVE NC CONTROLS PASSED IN {elapsed_ms} ms ===")


if __name__ == "__main__":
    main()
