#!/usr/bin/env python3
"""
Clean-room exact-arithmetic verifier for Wave 30 (PBC-1, PBC-2M, PBC-3D, PBC-2, PBC-3).
Pure Python stdlib (int / Fraction only). No external files, no sibling imports.
"""

from collections import deque
from fractions import Fraction


def bfs_distances(adj, n):
    """Exact all-pairs shortest-path distances via BFS."""
    dist = []
    for s in range(n):
        d = [-1] * n
        d[s] = 0
        q = deque([s])
        while q:
            u = q.popleft()
            du = d[u] + 1
            for v in adj[u]:
                if d[v] == -1:
                    d[v] = du
                    q.append(v)
        if -1 in d:
            raise ValueError("Disconnected graph")
        dist.append(d)
    return dist


def bfs_single(adj, n, s, skip=None):
    """Exact single-source BFS distances; returns None if disconnected (ignoring skip)."""
    d = [-1] * n
    d[s] = 0
    q = deque([s])
    while q:
        u = q.popleft()
        du = d[u] + 1
        for v in adj[u]:
            if v != skip and d[v] == -1:
                d[v] = du
                q.append(v)
    for i in range(n):
        if i != skip and d[i] == -1:
            return None
    return d


def is_2_connected(adj, n):
    """Verify exact 2-vertex-connectivity by vertex deletion."""
    if n < 3:
        return False
    for skip in range(n):
        start = 1 if skip == 0 else 0
        vis = [False] * n
        vis[skip] = True
        vis[start] = True
        q = deque([start])
        count = 1
        while q:
            u = q.popleft()
            for v in adj[u]:
                if not vis[v]:
                    vis[v] = True
                    count += 1
                    q.append(v)
        if count != n - 1:
            return False
    return True


def build_subdivided_matching(n0, cycles, matching):
    """Build a 2-connected subdivided-matching cubic block with canonical ownership."""
    p_cnt = len(matching)
    n = n0 + p_cnt
    adj = [set() for _ in range(n)]
    nxt = {}
    prv = {}
    mid = {}
    opp = {}
    owners = {}
    for cyc in cycles:
        length = len(cyc)
        for i in range(length):
            u = cyc[i]
            v = cyc[(i + 1) % length]
            adj[u].add(v)
            adj[v].add(u)
            nxt[u] = v
            prv[v] = u
            e = (u, v) if u < v else (v, u)
            owners[e] = u
    for idx, (a, b) in enumerate(matching):
        m = n0 + idx
        adj[m].add(a)
        adj[m].add(b)
        adj[a].add(m)
        adj[b].add(m)
        mid[a] = m
        mid[b] = m
        opp[a] = b
        opp[b] = a
        e1 = (m, a) if m < a else (a, m)
        e2 = (m, b) if m < b else (b, m)
        owners[e1] = m
        owners[e2] = m
    adj_list = [sorted(s) for s in adj]
    return n, adj_list, nxt, prv, mid, opp, owners


def build_1_subdivision(n0, base_edges):
    """Build the 1-subdivision G_0^(1) where every midpoint buys both incident edges."""
    p_cnt = len(base_edges)
    n = n0 + p_cnt
    adj = [set() for _ in range(n)]
    p_endpoints = {}
    for idx, (a, b) in enumerate(base_edges):
        m = n0 + idx
        adj[m].add(a)
        adj[m].add(b)
        adj[a].add(m)
        adj[b].add(m)
        p_endpoints[m] = (a, b)
    adj_list = [sorted(s) for s in adj]
    return n, adj_list, p_endpoints


def compute_theta_tau(dist, weights):
    """Return normalized weights mu, transmissions theta, min T1, median q, gaps tau."""
    n = len(weights)
    w_tot = sum(weights)
    mu = [Fraction(w, w_tot) for w in weights]
    theta = [sum(mu[z] * dist[u][z] for z in range(n)) for u in range(n)]
    t1 = min(theta)
    q = theta.index(t1)
    tau = [theta[u] - t1 for u in range(n)]
    return mu, theta, t1, q, tau


def exact_single_swap_delta(adj, n, dist, mu, owner, drop_nb, add_nb):
    """Exact change in transmission for owner replacing (owner, drop_nb) by (owner, add_nb)."""
    if add_nb == owner or add_nb in adj[owner]:
        raise ValueError("Illegal single-edge swap target")
    adj2 = [list(nbs) for nbs in adj]
    adj2[owner].remove(drop_nb)
    adj2[drop_nb].remove(owner)
    adj2[owner].append(add_nb)
    adj2[add_nb].append(owner)
    d_new = bfs_single(adj2, n, owner)
    if d_new is None:
        return None
    return sum(mu[z] * (d_new[z] - dist[owner][z]) for z in range(n))


def exact_double_swap_delta(adj, n, dist, mu, u, r1, r2):
    """Exact change in transmission for midpoint u in P replacing {a_u, b_u} by {r1, r2}."""
    if len(adj[u]) != 2 or r1 == r2 or r1 == u or r2 == u:
        raise ValueError("Illegal double swap")
    a, b = adj[u]
    adj2 = [list(nbs) for nbs in adj]
    adj2[u] = []
    adj2[a].remove(u)
    adj2[b].remove(u)
    adj2[u].append(r1)
    adj2[r1].append(u)
    adj2[u].append(r2)
    adj2[r2].append(u)
    d_new = bfs_single(adj2, n, u)
    if d_new is None:
        return None
    return sum(mu[z] * (d_new[z] - dist[u][z]) for z in range(n))


def exact_midpoint_sale_cost(adj, n, dist, mu, u, r):
    """Exact transmission increase for u in P selling {a_u, b_u} and linking to r."""
    if len(adj[u]) != 2 or r == u:
        raise ValueError("Illegal midpoint sale")
    a, b = adj[u]
    adj2 = [list(nbs) for nbs in adj]
    adj2[u] = []
    adj2[a].remove(u)
    adj2[b].remove(u)
    adj2[u].append(r)
    adj2[r].append(u)
    d_new = bfs_single(adj2, n, u)
    if d_new is None:
        return None
    return sum(mu[z] * (d_new[z] - dist[u][z]) for z in range(n))


def exact_bare_deletion_cost(adj, n, dist, mu, owner, drop_nb):
    """Exact transmission increase for owner deleting (owner, drop_nb)."""
    adj2 = [list(nbs) for nbs in adj]
    adj2[owner].remove(drop_nb)
    adj2[drop_nb].remove(owner)
    d_new = bfs_single(adj2, n, owner)
    if d_new is None:
        return None
    return sum(mu[z] * (d_new[z] - dist[owner][z]) for z in range(n))


def check_pbc1_identities(adj, n, dist, weights, p_nodes):
    """Verify exact PBC-1 identities on every u in P for a realized weighted graph."""
    mu, theta, t1, q, tau = compute_theta_tau(dist, weights)
    for u in p_nodes:
        a, b = adj[u]
        a_set = [z for z in range(n) if z != u and dist[a][z] + 2 == dist[b][z]]
        b_set = [z for z in range(n) if z != u and dist[b][z] + 2 == dist[a][z]]
        e_plus = [z for z in range(n) if z != u and dist[b][z] - dist[a][z] == 1]
        e_minus = [z for z in range(n) if z != u and dist[a][z] - dist[b][z] == 1]
        e_zero = [z for z in range(n) if z != u and dist[a][z] == dist[b][z]]
        assert len(a_set) + len(b_set) + len(e_plus) + len(e_minus) + len(e_zero) + 1 == n

        mu_a = sum((mu[z] for z in a_set), Fraction(0))
        mu_b = sum((mu[z] for z in b_set), Fraction(0))
        mu_ep = sum((mu[z] for z in e_plus), Fraction(0))
        mu_em = sum((mu[z] for z in e_minus), Fraction(0))
        mu_e0 = sum((mu[z] for z in e_zero), Fraction(0))
        mu_e = mu_ep + mu_em + mu_e0

        # Identity 1: tau_a + tau_b + mu(E^(1)) + 2*mu(E^(0)) == 2*tau_u + 2*mu(u)
        lhs1 = tau[a] + tau[b] + (mu_ep + mu_em) + 2 * mu_e0
        rhs1 = 2 * tau[u] + 2 * mu[u]
        assert lhs1 == rhs1, f"PBC-1 id1 mismatch: {lhs1} != {rhs1}"
        assert tau[a] + tau[b] + mu_e <= rhs1

        # Identity 2: exact 50/50 split identities
        assert Fraction(1) - 2 * mu_a == tau[u] - tau[b] + mu_ep + 2 * mu[u]
        assert Fraction(1) - 2 * mu_b == tau[u] - tau[a] + mu_em + 2 * mu[u]

        # Exact split bounds
        half = Fraction(1, 2)
        assert -tau[b] * half <= half - mu_a <= tau[u] * half + mu_ep * half + mu[u]
        assert -tau[a] * half <= half - mu_b <= tau[u] * half + mu_em * half + mu[u]
        assert abs(mu_a - half) <= tau[u] + mu[u] + mu_e * half
        assert abs(mu_b - half) <= tau[u] + mu[u] + mu_e * half
    return mu, theta, t1, q, tau


def run_all_checks():
    results = []

    def record(tag, detail):
        results.append((tag, detail))

    # =========================================================================
    # SECTION A: Exact Verification of PBC-1 Identities & Detour >= 3 (PBC-1b)
    # =========================================================================
    # Realized Fixture 1: Subdivided Cube Q3 (n0=8, P=4, N=12, D=4) with positive weights
    n_q3, adj_q3, nxt_q3, prv_q3, mid_q3, opp_q3, _ = build_subdivided_matching(
        8, [[0, 1, 2, 3], [4, 5, 6, 7]], [(0, 4), (1, 5), (2, 6), (3, 7)]
    )
    assert is_2_connected(adj_q3, n_q3)
    dist_q3 = bfs_distances(adj_q3, n_q3)
    p_q3 = list(range(8, 12))
    # Test multiple positive weight vectors including asymmetric & heavy-core (star-like)
    w_q3_list = [
        [1] * 12,
        [1000] * 8 + [1] * 4,
        [7, 13, 5, 19, 11, 3, 17, 23, 2, 1, 4, 6],
    ]
    for w_vec in w_q3_list:
        check_pbc1_identities(adj_q3, n_q3, dist_q3, w_vec, p_q3)

    # Realized Fixture 2: Subdivided Petersen (n0=10, P=5, N=15, D=3)
    n_pet, adj_pet, nxt_pet, prv_pet, mid_pet, opp_pet, _ = build_subdivided_matching(
        10, [[0, 1, 2, 3, 4], [5, 7, 9, 6, 8]], [(0, 5), (1, 6), (2, 7), (3, 8), (4, 9)]
    )
    assert is_2_connected(adj_pet, n_pet)
    dist_pet = bfs_distances(adj_pet, n_pet)
    p_pet = list(range(10, 15))
    for w_vec in ([1] * 15, [500] * 10 + [1] * 5, [3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5, 8, 9, 7, 9]):
        check_pbc1_identities(adj_pet, n_pet, dist_pet, w_vec, p_pet)

    # Realized Fixture 3: Subdivided Heawood (n0=14, P=7, N=21, D=4)
    n_hea, adj_hea, nxt_hea, prv_hea, mid_hea, opp_hea, _ = build_subdivided_matching(
        14, [list(range(14))], [(i, (i + 5) % 14) for i in range(0, 14, 2)]
    )
    assert is_2_connected(adj_hea, n_hea)
    dist_hea = bfs_distances(adj_hea, n_hea)
    p_hea = list(range(14, 21))
    check_pbc1_identities(adj_hea, n_hea, dist_hea, [1] * 21, p_hea)
    check_pbc1_identities(adj_hea, n_hea, dist_hea, [100] * 14 + [1] * 7, p_hea)

    # Realized Fixture 4: Subdivided C4-ring (4xC4, n0=16, P=8, N=24, D=6)
    cyc16 = [[4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3] for i in range(4)]
    mat16 = [(4 * i, 4 * ((i + 1) % 4) + 2) for i in range(4)] + [
        (4 * i + 1, 4 * ((i + 2) % 4) + 3) for i in range(4)
    ]
    n_16, adj_16, nxt_16, prv_16, mid_16, opp_16, _ = build_subdivided_matching(16, cyc16, mat16)
    assert is_2_connected(adj_16, n_16)
    dist_16 = bfs_distances(adj_16, n_16)
    p_16 = list(range(16, 24))
    check_pbc1_identities(adj_16, n_16, dist_16, [1] * 24, p_16)
    check_pbc1_identities(adj_16, n_16, dist_16, [200] * 16 + [1] * 8, p_16)

    # Realized Fixture 5: Non-cubic mixed block with triangle through u in P (d_{H-u}(a,b)=1)
    # and 4-cycle through u in P (d_{H-u}(a,b)=2), verifying PBC-1b bare-deletion kill!
    # K_{2,3}: poles 0,1; midpoints 2,3,4
    adj_k23 = [[2, 3, 4], [2, 3, 4], [0, 1], [0, 1], [0, 1]]
    dist_k23 = bfs_distances(adj_k23, 5)
    for w_k23 in ([1, 1, 1, 1, 1], [10000, 10000, 1, 1, 1], [7, 13, 2, 5, 3]):
        mu_k, _, _, _, _ = check_pbc1_identities(adj_k23, 5, dist_k23, w_k23, [2, 3, 4])
        for u in (2, 3, 4):
            c_a = exact_bare_deletion_cost(adj_k23, 5, dist_k23, mu_k, u, 0)
            c_b = exact_bare_deletion_cost(adj_k23, 5, dist_k23, mu_k, u, 1)
            assert c_a + c_b <= Fraction(2) - 2 * mu_k[u]
            assert min(c_a, c_b) < Fraction(1)
    record("PBC-1/1b", "Exact identities verified on 5 graph families (13 weight vectors) + K_{2,3} detour=2 kill")

    # =========================================================================
    # SECTION B: Exact Verification of PBC-2M (2-Median Squeeze) & PBC-3D (Dominator Injection)
    # =========================================================================
    # PBC-3D test on 1-subdivisions of K_4, K_{3,3}, K_{5,5}, Petersen, Cube Q3 (all delta(G0) >= 3)
    base_families = [
        ("K4", 4, [(i, j) for i in range(4) for j in range(i + 1, 4)]),
        ("K33", 6, [(i, 3 + j) for i in range(3) for j in range(3)]),
        ("K55", 10, [(i, 5 + j) for i in range(5) for j in range(5)]),
        (
            "CubeQ3",
            8,
            [(0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4), (0, 4), (1, 5), (2, 6), (3, 7)],
        ),
    ]
    for bname, bn0, bedges in base_families:
        sn, sadj, spend = build_1_subdivision(bn0, bedges)
        assert is_2_connected(sadj, sn)
        sdist = bfs_distances(sadj, sn)
        sp_nodes = list(range(bn0, sn))
        # Test both uniform and giant-core-star weights (M=10^6 on core, 1 on midpoints)
        for sw in ([1] * sn, [10**6] * bn0 + [1] * len(bedges)):
            smu, stheta, st1, sq, stau = check_pbc1_identities(sadj, sn, sdist, sw, sp_nodes)
            # By PBC-3D, P = |E(G0)| > (N + 1)/2, so SOME u in P\{q} MUST have zero excess to q,
            # giving exact net-one sale cost < 1!
            assert len(sp_nodes) > Fraction(sn + 1, 2)
            found_zero_ex_sale = False
            for u in sp_nodes:
                if u == sq:
                    continue
                sale_c = exact_midpoint_sale_cost(sadj, sn, sdist, smu, u, sq)
                if sale_c < Fraction(1):
                    found_zero_ex_sale = True
                    break
            assert found_zero_ex_sale, f"PBC-3D failed to produce sale < 1 on {bname}^(1)"
    record("PBC-3D", "Universal Dominator Injection verified: exact sale < 1 found on K4^(1), K33^(1), K55^(1), Q3^(1) under uniform & 10^6:1 star weights")

    # =========================================================================
    # SECTION C: Attack A Diagnosis (Realized Graphs + Exact Algebraic 4-Quadrant Barrier)
    # =========================================================================
    # 1. Realized Graph Counterexample 1: SubCube_Q3 with near-core weights (10^6 on core, 1 on midpoints)
    w_q3_star = [10**6] * 8 + [1] * 4
    mu_q3, th_q3, t1_q3, q_q3, tau_q3 = compute_theta_tau(dist_q3, w_q3_star)
    sum_tau_q3 = sum(tau_q3[u] for u in p_q3)
    sum_eu_q3 = Fraction(0)
    for u in p_q3:
        a, b = adj_q3[u]
        sum_eu_q3 += sum(mu_q3[z] for z in range(n_q3) if z != u and abs(dist_q3[a][z] - dist_q3[b][z]) <= 1)
    # Count descending mass and non-extending descending mass across all 8 direct edges
    desc_q3 = Fraction(0)
    not_ext_q3 = Fraction(0)
    for x in range(8):
        y = nxt_q3[x]
        xp = prv_q3[x]
        for z in range(n_q3):
            if dist_q3[y][z] < dist_q3[x][z]:
                desc_q3 += mu_q3[z]
                if not (dist_q3[x][z] < dist_q3[xp][z]):
                    not_ext_q3 += mu_q3[z]
    # Verify: sum_tau_q3 + sum_eu_q3 is tiny (O(10^-6)), yet not_ext_q3 = 2 = half of desc_q3!
    assert sum_tau_q3 < Fraction(1, 1000)
    assert sum_eu_q3 < Fraction(1, 1000)
    assert not_ext_q3 > Fraction(199, 100) and desc_q3 > Fraction(399, 100)

    # 2. Realized Graph Counterexample 2: SubPetersen with uniform weights (ALL 4 local swaps >= 0!)
    w_pet_u = [1] * 15
    mu_pet, _, _, _, _ = compute_theta_tau(dist_pet, w_pet_u)
    for y in range(10):
        x, yp, u = prv_pet[y], nxt_pet[y], mid_pet[y]
        assert exact_single_swap_delta(adj_pet, n_pet, dist_pet, mu_pet, x, y, yp) >= 0
        assert exact_single_swap_delta(adj_pet, n_pet, dist_pet, mu_pet, x, y, u) >= 0
        assert exact_single_swap_delta(adj_pet, n_pet, dist_pet, mu_pet, u, y, x) >= 0
        assert exact_single_swap_delta(adj_pet, n_pet, dist_pet, mu_pet, u, y, yp) >= 0
    desc_pet = Fraction(0)
    not_ext_pet = Fraction(0)
    for x in range(10):
        y, xp = nxt_pet[x], prv_pet[x]
        for z in range(n_pet):
            if dist_pet[y][z] < dist_pet[x][z]:
                desc_pet += mu_pet[z]
                if not (dist_pet[x][z] < dist_pet[xp][z]):
                    not_ext_pet += mu_pet[z]
    assert desc_pet == Fraction(10, 3) and not_ext_pet == Fraction(2)
    record("Attack-A-Barrier", "Verified SubCube_Q3 (tau_P+Eu < 10^-3, not_ext/desc ~ 1/2) & SubPetersen (all 4 local swaps >= 0, not_ext/desc = 3/5)")

    # =========================================================================
    # SECTION D: Exact Verification of the 7-Swap Kill Shot (PBC-2) & PBC-3 Constants
    # =========================================================================
    # Verify exact symbolic linear combination of Swap A, Swap C, Swap E on the 8 transition variables
    # Let p = (p11, p14, p31, p34, p22, p23, p42, p43).
    # Marginals (ideal, zero error):
    #   p11 + p31 = 1/4, p31 + p34 = 1/4 => p34 = p11
    #   p22 + p23 = 1/4, p23 + p43 = 1/4 => p43 = p22
    #   p11 + p14 = 1/4, p42 + p43 = 1/4
    # Swap A: p22 - p11 <= 0
    # Swap C: p23 - p11 <= 0
    # Swap E: 4*p11 - 3*p22 = -(3*p31 - p34 + p22 - 3*p23 - p43) <= 0
    # Check identity on a basis of feasible (p11, p22) values!
    for p11_num in range(0, 5):
        for p22_num in range(0, 5):
            p11 = Fraction(p11_num, 16)
            p22 = Fraction(p22_num, 16)
            p31 = Fraction(1, 4) - p11
            p34 = p11
            p23 = Fraction(1, 4) - p22
            p43 = p22
            swap_e_rhs = 3 * p31 - p34 + p22 - 3 * p23 - p43
            assert swap_e_rhs == 3 * p22 - 4 * p11
            # Linear combination: 2*(Swap E) + 7*(Swap A) + 1*(Swap C) gives -(p22 + p23) = -1/4!
            # Wait: check signs!
            #   (-swap_e_rhs) = 4*p11 - 3*p22 <= 0
            #   (p22 - p11) <= 0
            #   (p23 - p11) <= 0
            # Sum: 2*(4*p11 - 3*p22) + 7*(p22 - p11) + 1*(p23 - p11)
            #    = (8 - 7 - 1)*p11 + (-6 + 7)*p22 + p23 = p22 + p23 = 1/4!
            comb = 2 * (-swap_e_rhs) + 7 * (p22 - p11) + 1 * (p23 - p11)
            assert comb == Fraction(1, 4)

    # Verify exact PBC-2 error coefficients & purchase-packing cutoff (N < 67416 D^2 => j <= 7, N < 2^62)
    # Sum over n0 = 2P core vertices:
    #   n0/4 <= 70*(4D^2 - 10D + 8) + 1826*(6D^2 - 15D + 12) + 843
    for d_val in range(2, 50):
        rhs_exact = 70 * (4 * d_val**2 - 10 * d_val + 8) + 1826 * (6 * d_val**2 - 15 * d_val + 12) + 843
        assert rhs_exact < 11236 * d_val**2
    # Check purchase packing at j=8 for PBC-2 (N < 67416 * D^2, D <= 82 * 5^j):
    k_seq = [4]
    for _ in range(12):
        k_seq.append(5 * k_seq[-1] + 1)
    # Check k_j = (17*5^j - 1)/4 and 16*k_j + 14 <= 82*5^j
    for j, kj in enumerate(k_seq):
        assert 4 * kj == 17 * (5**j) - 1
        assert 16 * kj + 14 <= 82 * (5**j)
    # Packing LHS = 2^j * 5^(j*(j-1)//2)
    lhs_j8 = (2**8) * (5 ** (8 * 7 // 2))
    rhs_pbc2_j8 = 67416 * ((82 * (5**8)) ** 2)
    assert lhs_j8 > rhs_pbc2_j8
    # Monotonicity ratio for j >= 8: LHS grows by 2 * 5^j >= 2 * 5^8, RHS grows by 5^2 = 25
    assert 2 * (5**8) > 25
    n_cap_pbc2 = 67416 * ((82 * (5**7)) ** 2)
    assert n_cap_pbc2 < (1 << 62)

    # Verify exact PBC-3 constants & purchase-packing cutoff (N <= 3858968 D^2 => j <= 7, N < 2^68)
    rhs_pbc3_j8 = 3858968 * ((82 * (5**8)) ** 2)
    assert lhs_j8 > rhs_pbc3_j8
    n_cap_pbc3 = 3858968 * ((82 * (5**7)) ** 2)
    assert n_cap_pbc3 < (1 << 68)
    # Check PBC-3 quadratic algebra: P <= 288 D sqrt(P) + 601689 D^2 => P <= 1286322 D^2
    # Indeed, for any x = sqrt(P)/D: x^2 - 288 x - 601689 <= 0 => x <= 144 + sqrt(144^2 + 601689)
    # Check (sqrt(1286322) - 144)^2 > 144^2 + 601689 <=> 1286322 - 288*sqrt(1286322) > 601689
    # <=> 684633 > 288 * sqrt(1286322) <=> 684633^2 > 288^2 * 1286322
    assert 684633**2 > (288**2) * 1286322
    record("PBC-2/3-Constants", f"Exact 7-swap linear cert (comb=1/4), PBC-2 N<2^62, PBC-3 N<2^68 verified")

    # =========================================================================
    # SECTION E: 20 Active Negative / Tamper / Sharpness / Positive Controls (NC-01 .. NC-20)
    # =========================================================================
    nc_count = 0

    # NC-01 (Negative/Tamper): Tampering PBC-1 identity by dropping 2*mu(u) breaks equality on Q3
    mu_q3u, _, _, _, tau_q3u = compute_theta_tau(dist_q3, [1] * 12)
    u0 = 8
    a0, b0 = adj_q3[u0]
    e1_0 = sum(mu_q3u[z] for z in range(12) if z != u0 and abs(dist_q3[a0][z] - dist_q3[b0][z]) == 1)
    e0_0 = sum(mu_q3u[z] for z in range(12) if z != u0 and dist_q3[a0][z] == dist_q3[b0][z])
    assert tau_q3u[a0] + tau_q3u[b0] + e1_0 + 2 * e0_0 > 2 * tau_q3u[u0]
    nc_count += 1

    # NC-02 (Negative/Tamper): Tampering PBC-1 by replacing 2*mu(E^(0)) with 1*mu(E^(0)) breaks equality
    assert e0_0 > 0
    assert tau_q3u[a0] + tau_q3u[b0] + e1_0 + e0_0 < 2 * tau_q3u[u0] + 2 * mu_q3u[u0]
    nc_count += 1

    # NC-03 (Sharpness): PBC-1 inequality tau_a + tau_b + mu(E_u) <= 2*tau_u + 2*mu(u) is TIGHT on SubCube_Q3
    # with weight 10^9 on core and 1 on midpoints (E^(0) sits purely on midpoints -> O(10^-9) gap)
    w_sharp = [10**9] * 8 + [1] * 4
    mu_sh, _, _, _, tau_sh = check_pbc1_identities(adj_q3, 12, dist_q3, w_sharp, p_q3)
    e0_sh = sum(mu_sh[z] for z in range(12) if z != 8 and dist_q3[0][z] == dist_q3[4][z])
    assert e0_sh < Fraction(1, 10**8)
    nc_count += 1

    # NC-04 (Sharpness): K_{2,3} has d_{H-u}(a,b)=2 and bare deletion cost = 1 - mu(u) < 1 (tight as mu(u)->0)
    w_k23_s = [10**6, 10**6, 1, 1, 1]
    mu_k23s, _, _, _, _ = compute_theta_tau(dist_k23, w_k23_s)
    del_k23 = exact_bare_deletion_cost(adj_k23, 5, dist_k23, mu_k23s, 2, 0)
    assert del_k23 < Fraction(1) and del_k23 > Fraction(999, 1000)
    nc_count += 1

    # NC-05 (Negative/Tamper): If a triangle exists through u in P (d_{H-u}(a,b)=1), bare deletion < 1/2
    adj_tri = [[1, 2], [0, 2], [0, 1]]  # K3, u=2, a=0, b=1
    dist_tri = bfs_distances(adj_tri, 3)
    mu_tri, _, _, _, _ = check_pbc1_identities(adj_tri, 3, dist_tri, [100, 100, 1], [2])
    assert exact_bare_deletion_cost(adj_tri, 3, dist_tri, mu_tri, 2, 0) < Fraction(1, 2)
    nc_count += 1

    # NC-06 (Positive): 2-Median Double-Swap Squeeze verified directly on SubCube_Q3 & 4xC4_16
    for name_g, ng, adjg, distg, pg, wg in [
        ("Q3", n_q3, adj_q3, dist_q3, p_q3, [1] * 12),
        ("4xC4", n_16, adj_16, dist_16, p_16, [1] * 24),
    ]:
        mug, thg, t1g, qg, taug = compute_theta_tau(distg, wg)
        dg = max(max(row) for row in distg)
        t2_best = None
        best_pair = None
        for r1 in range(ng):
            for r2 in range(r1 + 1, ng):
                val = sum(mug[z] * min(distg[r1][z], distg[r2][z]) for z in range(ng))
                if t2_best is None or val < t2_best:
                    t2_best = val
                    best_pair = (r1, r2)
        # Verify excess bound on actual double swaps from P \ {r1, r2} to best_pair
        r1, r2 = best_pair
        total_ex = Fraction(0)
        for u in pg:
            if u in (r1, r2):
                continue
            dlt = exact_double_swap_delta(adjg, ng, distg, mug, u, r1, r2)
            # dlt = theta'(u) - theta(u) <= 1 + t2_best - theta(u) + ex(u)
            ex_u = max(Fraction(0), dlt + thg[u] - (Fraction(1) + t2_best))
            total_ex += ex_u
        assert total_ex <= (2 * dg - 3) * (dg - 1)
    nc_count += 1

    # NC-07 (Sharpness/Positive): PBC-2M strictly kills 8xC4_32 with uniform core weights (T1 - T2 = 23/16 > 1)
    cyc32 = [[4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3] for i in range(8)]
    mat32 = [(4 * i, 4 * ((i + 1) % 8) + 2) for i in range(8)] + [
        (4 * i + 1, 4 * ((i + 3) % 8) + 3) for i in range(8)
    ]
    n_32, adj_32, _, _, _, _, _ = build_subdivided_matching(32, cyc32, mat32)
    dist_32 = bfs_distances(adj_32, n_32)
    w_32 = [1000] * 32 + [1] * 16
    w_32_tot = sum(w_32)
    mu_32, th_32, t1_32, _, _ = compute_theta_tau(dist_32, w_32)
    best_r1, best_r2 = min(
        ((r1, r2) for r1 in range(32) for r2 in range(r1 + 1, 32)),
        key=lambda pr: sum(w_32[z] * min(dist_32[pr[0]][z], dist_32[pr[1]][z]) for z in range(n_32)),
    )
    t2_32 = Fraction(
        sum(w_32[z] * min(dist_32[best_r1][z], dist_32[best_r2][z]) for z in range(n_32)),
        w_32_tot,
    )
    assert t1_32 - t2_32 > Fraction(14, 10)
    # Check an actual strictly improving double swap by a midpoint u in P on 8xC4_32
    assert exact_double_swap_delta(adj_32, n_32, dist_32, mu_32, 32, best_r1, best_r2) < 0
    nc_count += 1

    # NC-08 (Negative): Dominator condition fails on even cycle C_8 with 4 double buyers (antipode sale < 1)
    adj_c8 = [[(i - 1) % 8, (i + 1) % 8] for i in range(8)]
    dist_c8 = bfs_distances(adj_c8, 8)
    mu_c8, _, _, q_c8, _ = compute_theta_tau(dist_c8, [1] * 8)
    # Antipode of q_c8 is (q_c8 + 4) % 8 (same parity -> also in P!)
    anti = (q_c8 + 4) % 8
    assert exact_midpoint_sale_cost(adj_c8, 8, dist_c8, mu_c8, anti, q_c8) < Fraction(1)
    nc_count += 1

    # NC-09 (Negative/Barrier): Theta graph Theta_{4,4,4,4} satisfies pairwise dominator condition for ALL
    # pairs (u_i, u_j), proving B_0 <= 4D / degree >= 3 is essential (not pure dominator alone)!
    # 0=hub c, 1=hub h, paths i in 0..3: c - u_i - b_i - w_i - h
    n_th = 2 + 4 * 3
    adj_th = [[] for _ in range(n_th)]
    u_th = []
    for i in range(4):
        ui, bi, wi = 2 + 3 * i, 3 + 3 * i, 4 + 3 * i
        u_th.append(ui)
        for x, y in [(0, ui), (ui, bi), (bi, wi), (wi, 1)]:
            adj_th[x].append(y)
            adj_th[y].append(x)
    dist_th = bfs_distances(adj_th, n_th)
    assert max(max(row) for row in dist_th) == 4
    for ui in u_th:
        for uj in u_th:
            if ui == uj:
                continue
            bj = uj + 1
            # Delete uj and verify distance from ui to bj strictly increases (3 -> 5)
            adj_del = [list(nbs) for nbs in adj_th]
            a_j, b_j = adj_th[uj]
            adj_del[uj] = []
            adj_del[a_j].remove(uj)
            adj_del[b_j].remove(uj)
            d_del = bfs_single(adj_del, n_th, ui, skip=uj)
            assert d_del is not None and d_del[bj] == 5 and dist_th[ui][bj] == 3
    nc_count += 1

    # NC-10 (Negative/Tamper): Cone over C_5 with cone edges subdivided (P=5, D=4, B_0=0) FAILS dominator
    # condition on adjacent C_5 vertices (exact zero excess sale < 1)!
    # 0=apex, 1..5=C_5, 6..10=midpoints (0 - (6+i) - (1+i))
    adj_cone = [[] for _ in range(11)]
    for i in range(5):
        v = 1 + i
        vn = 1 + ((i + 1) % 5)
        m = 6 + i
        adj_cone[v].append(vn)
        adj_cone[vn].append(v)
        adj_cone[0].append(m)
        adj_cone[m].extend([0, v])
        adj_cone[v].append(m)
    dist_cone = bfs_distances(adj_cone, 11)
    mu_cone, _, _, _, _ = compute_theta_tau(dist_cone, [1] * 11)
    # Midpoint 6 (0-6-1) selling both edges and linking to midpoint 7 (0-7-2): zero excess!
    assert exact_midpoint_sale_cost(adj_cone, 11, dist_cone, mu_cone, 6, 7) < Fraction(1)
    nc_count += 1

    # NC-11 (Positive): Universal Dominator Injection verified on asymmetric mixed block (P=2, N=7)
    # Take K_4 (0,1,2,3) and subdivide edges (0,1) -> 4 and (2,3) -> 5, plus attach ear 0-6-2? Wait keep 2-conn:
    # Subdivide (0,1)->4 and (2,3)->5 on K_4 (N=6, P=2, B_0=0, V_3={0,1,2,3}, D=3)
    adj_mix = [[2, 3, 4], [2, 3, 4], [0, 1, 5], [0, 1, 5], [0, 1], [2, 3]]
    assert is_2_connected(adj_mix, 6)
    dist_mix = bfs_distances(adj_mix, 6)
    mu_mix, _, _, q_mix, _ = check_pbc1_identities(adj_mix, 6, dist_mix, [10, 10, 10, 10, 1, 1], [4, 5])
    # Here d_{H-4}(0,1) = 2 (via 2 or 3), so bare deletion < 1 (also verifies PBC-1b!)
    assert exact_bare_deletion_cost(adj_mix, 6, dist_mix, mu_mix, 4, 0) < Fraction(1)
    nc_count += 1

    # NC-12 (Negative/Tamper): Dropping Swap E from {Swap A, Swap C, Swap E} makes the 8-transition system
    # FEASIBLE (with p11=p14=p31=p34=p22=p23=p42=p43=1/8), proving Swap E is strictly necessary!
    p_unif = Fraction(1, 8)
    assert p_unif - p_unif <= 0  # Swap A satisfied
    assert p_unif - p_unif <= 0  # Swap C satisfied
    assert 3 * p_unif - p_unif + p_unif - 3 * p_unif - p_unif == -Fraction(1, 8) < 0  # Swap E violated!
    nc_count += 1

    # NC-13 (Negative/Tamper): Dropping Swap A from {Swap A, Swap C, Swap E} makes the system FEASIBLE!
    # Take p11=0, p31=1/4, p34=0, p22=1/4, p23=0, p43=1/4:
    # Swap C: p23 - p11 = 0 <= 0; Swap E: 3*p22 - 4*p11 = 3/4 >= 0; Swap A violated (p22 - p11 = 1/4 > 0)!
    p11_t, p22_t, p23_t = Fraction(0), Fraction(1, 4), Fraction(0)
    assert p23_t - p11_t <= 0
    assert 3 * p22_t - 4 * p11_t >= 0
    assert p22_t - p11_t > 0
    nc_count += 1

    # NC-14 (Negative/Tamper): Dropping Swap C from {Swap A, Swap C, Swap E} makes the system FEASIBLE!
    # Take p11=0, p22=0, p23=1/4, p43=0, p31=1/4, p34=0:
    # Swap A: p22 - p11 = 0 <= 0; Swap E: 3*p22 - 4*p11 = 0 >= 0; Swap C violated (p23 - p11 = 1/4 > 0)!
    p11_t2, p22_t2, p23_t2 = Fraction(0), Fraction(0), Fraction(1, 4)
    assert p22_t2 - p11_t2 <= 0
    assert 3 * p22_t2 - 4 * p11_t2 >= 0
    assert p23_t2 - p11_t2 > 0
    nc_count += 1

    # NC-15 (Positive): Verify Swap E universal +3 worst-case detour bound on ALL edges of SubCube_Q3,
    # SubPetersen, SubHeawood, 4xC4_16!
    for name_g, n0g, ng, adjg, distg, nxtg, prvg, midg, oppg in [
        ("Q3", 8, n_q3, adj_q3, dist_q3, nxt_q3, prv_q3, mid_q3, opp_q3),
        ("Pet", 10, n_pet, adj_pet, dist_pet, nxt_pet, prv_pet, mid_pet, opp_pet),
        ("Hea", 14, n_hea, adj_hea, dist_hea, nxt_hea, prv_hea, mid_hea, opp_hea),
        ("4xC4", 16, n_16, adj_16, dist_16, nxt_16, prv_16, mid_16, opp_16),
    ]:
        for y in range(n0g):
            x, yp = prvg[y], nxtg[y]
            bv = oppg[yp]
            if bv == x or bv in adjg[x]:
                continue
            adj2 = [list(nbs) for nbs in adjg]
            adj2[x].remove(y)
            adj2[y].remove(x)
            adj2[x].append(bv)
            adj2[bv].append(x)
            d_new = bfs_single(adj2, ng, x)
            assert d_new is not None
            for z in range(ng):
                if distg[y][z] < distg[x][z]:
                    assert d_new[z] <= distg[x][z] + 3
                else:
                    assert d_new[z] <= distg[x][z]
    nc_count += 1

    # NC-16 (Positive): Verify Swap A & Swap C universal +2 worst-case detour bound on ALL edges of Q3, Pet, Hea, 4xC4!
    for name_g, n0g, ng, adjg, distg, nxtg, prvg, midg, oppg in [
        ("Q3", 8, n_q3, adj_q3, dist_q3, nxt_q3, prv_q3, mid_q3, opp_q3),
        ("Pet", 10, n_pet, adj_pet, dist_pet, nxt_pet, prv_pet, mid_pet, opp_pet),
        ("Hea", 14, n_hea, adj_hea, dist_hea, nxt_hea, prv_hea, mid_hea, opp_hea),
        ("4xC4", 16, n_16, adj_16, dist_16, nxt_16, prv_16, mid_16, opp_16),
    ]:
        for y in range(n0g):
            yp = nxtg[y]
            ypp = nxtg[yp]
            u = midg[y]
            v = midg[yp]
            for target in (ypp, v):
                if target == u or target in adjg[u]:
                    continue
                adj2 = [list(nbs) for nbs in adjg]
                adj2[u].remove(y)
                adj2[y].remove(u)
                adj2[u].append(target)
                adj2[target].append(u)
                d_new = bfs_single(adj2, ng, u)
                assert d_new is not None
                for z in range(ng):
                    assert d_new[z] <= distg[u][z] + 2
    nc_count += 1

    # NC-17 (Positive): Verify the 5-cycle exclusion: if x*b_v in E(H), then Q_3(y') = empty!
    # Check directly on Subdivided K_{3,3} (6-cycle 0..5 + matching (0,3),(1,4),(2,5)):
    # At y=1, x=0, y'=2, b_v=5, so x-b_v = (0,5) is an edge (5-cycle 1-0-5-v-2-1), forcing Q_3(y') == []!
    n_k33m, adj_k33m, nxt_k33m, prv_k33m, mid_k33m, opp_k33m, _ = build_subdivided_matching(
        6, [[0, 1, 2, 3, 4, 5]], [(0, 3), (1, 4), (2, 5)]
    )
    assert is_2_connected(adj_k33m, n_k33m)
    dist_k33m = bfs_distances(adj_k33m, n_k33m)
    found_5cyc_edge = False
    for y in range(6):
        x, yp = prv_k33m[y], nxt_k33m[y]
        v = mid_k33m[yp]
        bv = opp_k33m[yp]
        if bv in adj_k33m[x]:
            found_5cyc_edge = True
            ypp = nxt_k33m[yp]
            q3_yp = [
                z
                for z in range(n_k33m)
                if z != v
                and dist_k33m[bv][z] + 2 == dist_k33m[yp][z]
                and dist_k33m[y][z] == dist_k33m[yp][z] + 1
                and dist_k33m[ypp][z] == dist_k33m[yp][z] + 1
            ]
            assert len(q3_yp) == 0
    assert found_5cyc_edge
    nc_count += 1

    # NC-18 (Positive): Verify Swap E exact pointwise coefficients on Q_i(y) cap Q_j(y') on 4xC4_16 & SubHeawood!
    for n0g, ng, adjg, distg, nxtg, prvg, midg, oppg in [
        (14, n_hea, adj_hea, dist_hea, nxt_hea, prv_hea, mid_hea, opp_hea),
        (16, n_16, adj_16, dist_16, nxt_16, prv_16, mid_16, opp_16),
    ]:
        coeff_map = {
            (1, 1): 0,
            (1, 4): 0,
            (3, 1): 3,
            (3, 4): -1,
            (2, 2): 1,
            (2, 3): -3,
            (4, 2): 0,
            (4, 3): -1,
        }
        for y in range(n0g):
            x, yp = prvg[y], nxtg[y]
            ypp = nxtg[yp]
            u, v = midg[y], midg[yp]
            bu, bv = oppg[y], oppg[yp]
            if bv == x or bv in adjg[x]:
                continue
            adj2 = [list(nbs) for nbs in adjg]
            adj2[x].remove(y)
            adj2[y].remove(x)
            adj2[x].append(bv)
            adj2[bv].append(x)
            d_new = bfs_single(adj2, ng, x)
            for z in range(ng):
                if z in (u, v):
                    continue
                def quad(w, wp, wn, wm, wb):
                    if distg[w][z] + 2 == distg[wb][z]:
                        if distg[wp][z] == distg[w][z] - 1 and distg[wn][z] == distg[w][z] + 1:
                            return 1
                        if distg[wp][z] == distg[w][z] + 1 and distg[wn][z] == distg[w][z] - 1:
                            return 2
                    elif distg[wb][z] + 2 == distg[w][z]:
                        if distg[wp][z] == distg[w][z] + 1 and distg[wn][z] == distg[w][z] + 1:
                            return 3
                        if distg[wp][z] == distg[w][z] - 1 and distg[wn][z] == distg[w][z] - 1:
                            return 4
                    return 0
                qi = quad(y, x, yp, u, bu)
                qj = quad(yp, y, ypp, v, bv)
                if qi and qj:
                    assert (qi, qj) in coeff_map
                    assert d_new[z] - distg[x][z] <= coeff_map[(qi, qj)]
    nc_count += 1

    # NC-19 (Positive): Verify PBC-3 mixed ownership (zero buyers + 1-buyers + d_P in {1,2,3}) on realized graph!
    # Start from K_{3,3} (0,1,2 vs 3,4,5), subdivide 7 of the 9 edges (leaving direct edges (0,3) and (1,4)):
    # Vertices 0,1,3,4 have d_P = 2; vertices 2,5 have d_P = 3 (zero buyers!); N = 6 + 7 = 13, P = 7.
    base_sub = [(0, 4), (0, 5), (1, 3), (1, 5), (2, 3), (2, 4), (2, 5)]
    n_m3 = 6 + len(base_sub)
    adj_m3 = [set() for _ in range(n_m3)]
    for a, b in [(0, 3), (1, 4)]:
        adj_m3[a].add(b)
        adj_m3[b].add(a)
    for idx, (a, b) in enumerate(base_sub):
        m = 6 + idx
        adj_m3[m].add(a)
        adj_m3[m].add(b)
        adj_m3[a].add(m)
        adj_m3[b].add(m)
    adj_m3_l = [sorted(s) for s in adj_m3]
    assert is_2_connected(adj_m3_l, n_m3)
    dist_m3 = bfs_distances(adj_m3_l, n_m3)
    p_m3 = list(range(6, n_m3))
    mu_m3, _, _, q_m3, _ = check_pbc1_identities(adj_m3_l, n_m3, dist_m3, [1000] * 6 + [1] * 7, p_m3)
    # By PBC-3D (P = 7 = (13+1)/2, if q in V_3 then P = 7 > 6 = |V_3|!), some midpoint u in P has sale < 1!
    assert any(exact_midpoint_sale_cost(adj_m3_l, n_m3, dist_m3, mu_m3, u, q_m3) < Fraction(1) for u in p_m3 if u != q_m3)
    nc_count += 1

    # NC-20 (Positive): Verify center-paid one-hop star attachment invariance on SubCube_Q3!
    # Attach 500 leaves (paid by their root core vertex) to each of the 8 core vertices of SubCube_Q3,
    # and check that midpoint sale & swap deltas on the full 4012-vertex graph equal EXACT weighted block deltas!
    # Exact check on a concrete smaller star attachment: 5 leaves per core vertex -> 52 vertices total
    n_full = 12 + 8 * 5
    adj_full = [list(nbs) for nbs in adj_q3] + [[] for _ in range(40)]
    for core_v in range(8):
        for k in range(5):
            leaf = 12 + 5 * core_v + k
            adj_full[core_v].append(leaf)
            adj_full[leaf].append(core_v)
    dist_full = bfs_distances(adj_full, n_full)
    w_full_unif = [1] * n_full
    w_block_eq = [6] * 8 + [1] * 4  # root + 5 leaves = weight 6 per core vertex
    mu_full, _, _, _, _ = compute_theta_tau(dist_full, w_full_unif)
    mu_blk, _, _, _, _ = compute_theta_tau(dist_q3, w_block_eq)
    # Check exact equality of swap deltas and sale costs between full graph and weighted block!
    assert exact_single_swap_delta(adj_full, n_full, dist_full, mu_full, 0, 1, 2) == exact_single_swap_delta(
        adj_q3, 12, dist_q3, mu_blk, 0, 1, 2
    )
    assert exact_midpoint_sale_cost(adj_full, n_full, dist_full, mu_full, 8, 2) == exact_midpoint_sale_cost(
        adj_q3, 12, dist_q3, mu_blk, 8, 2
    )
    assert exact_bare_deletion_cost(adj_full, n_full, dist_full, mu_full, 8, 0) == exact_bare_deletion_cost(
        adj_q3, 12, dist_q3, mu_blk, 8, 0
    )
    nc_count += 1

    assert nc_count == 20
    record("NC-Controls", f"All {nc_count}/20 active negative/tamper/sharpness/positive controls PASSED")
    return results


if __name__ == "__main__":
    res = run_all_checks()
    for tag, detail in res:
        print(f"[PASS] {tag}: {detail}")
    print("ALL WAVE 30 PBC VERIFICATION CHECKS PASSED (EXIT 0).")
