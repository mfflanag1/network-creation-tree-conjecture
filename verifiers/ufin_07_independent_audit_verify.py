#!/usr/bin/env python3
"""verify_audit.py -- independent hostile-audit verifier for the Theorem UFin-Unrestricted chain.

Written from scratch for FULL_PROOF_AUDIT.md (audit date 2026-12-09).  It does NOT import,
read or copy any campaign verifier; every engine below is re-implemented from the
mathematical statements in the audited reports.

Run:   python3 -I -S -B ufin_07_independent_audit_verify.py

Purity: stdlib only (fractions, itertools, collections, sys); no file or network I/O; no float
literals, no float(), zero ast.Div nodes (halving is written as * Fr(1, 2)); randomness
comes from a fixed-seed integer LCG, so every run is identical.

Sections
  A  1-bit local-tree Farkas engine: T0a, T0b, B23, B24, T1, T2, T3, T4 (profiles, swap
     upper bounds, max column = -gap, legality, diameter, exact caps)
  B  explicit multi-mark (m = 1, 2, 3) cross-check of the 1-bit compression (Lemma 3.1, Case I)
  C  24-row cubic intermediary certificate (bstar_endgame.md l.43-51) replay
  D  degree/purchase counting identity (Wave 36 Lemma 2.1) and the (M0) counterexample
  E  Subforest Contraction inequality on random marked forests
  F  5-row Stage-A collapse and M = 24 Stage-B absorption (printed and corrected (M0))
  G  Step-4 constants (RS_A, Q_B, P, N polynomial), J = 21 crossover, D_max, 2^339
  H  gap_packing iteration arithmetic
  I  auxiliary constants (orientation estimate, 24-row bookkeeping, m-P bound, codex s.9
     mixed-degree arithmetic, PBC-2M, B_0 bound)
  J  pointwise validation of the local rules on random girth->=8 graphs (exact BFS):
     U(g,k,l) swap bound, two-skip lemma at a cubic head, bstar (1) swap, b > 1/L^2 skip,
     edge-on-short-cycle lemma (deletion detour <= 2D)
  K  S(K_{2,3}) / S(K_{3,3}) single-edge tightness barrier: exact Nash-point slacks, the 5/3 and
     7/4 single-edge windows, relocation (sell 2, buy 1) tightness at alpha = W, and the failure of
     the PBC-3D conclusion when alpha = W and relay weights are 0 (why alpha > W / w > 0 are needed)
Exit code 0 iff every expected outcome (including every expected FAILURE of a faulty
step) is observed.
"""
from fractions import Fraction as Fr
from itertools import product
from collections import deque
import sys

RESULTS = []


def check(section, name, cond, info=""):
    ok = bool(cond)
    RESULTS.append((section, name, ok, info))
    if not ok:
        print("  [FAIL] %s | %s | %s" % (section, name, info))
    return ok


def ceil_fr(x):
    x = Fr(x)
    return -((-x.numerator) // x.denominator)


class LCG:
    """Deterministic 64-bit LCG (Knuth MMIX constants); integer-only."""

    def __init__(self, seed):
        self.s = seed % (1 << 64)

    def nxt(self):
        self.s = (6364136223846793005 * self.s + 1442695040888963407) % (1 << 64)
        return self.s >> 31

    def randint(self, lo, hi):
        return lo + self.nxt() % (hi - lo + 1)

    def choice(self, seq):
        return seq[self.randint(0, len(seq) - 1)]


def bfs(adj, src, skip=None):
    """Distances from src in adjacency dict/list adj, optionally ignoring undirected edge skip."""
    dist = {src: 0}
    dq = deque([src])
    while dq:
        x = dq.popleft()
        for y in adj[x]:
            if skip is not None and ((x, y) == skip or (y, x) == skip):
                continue
            if y not in dist:
                dist[y] = dist[x] + 1
                dq.append(y)
    return dist


def adj_of(nodes, edges):
    a = {v: [] for v in nodes}
    for x, y in edges:
        a[x].append(y)
        a[y].append(x)
    return a


# =====================================================================================
# Section A -- 1-bit local-tree Farkas engine (independent re-implementation)
# =====================================================================================
# Labels F(x) = d(x,Z) - d(l,Z) relative to the hub l.  Outside the declared exceptional
# sets: a mark u=(p,q) is a strict midpoint (F(u)=F(p)+-1, F(q)=F(p)+-2); adjacent sites
# differ by at most 1; every non-target site with all neighbours inside the tree has a
# strictly closer neighbour ("descent"); the hub l has a descent among its tree neighbours
# or among its m >= 1 other marks (bit delta = 1 iff some other mark descends).
SIGN = (-1, 1)
TERN = (-1, 0, 1)

CERTS = {
    'T0a': (2, [(1, ('F>=', 'bp')), (1, ('F<=', 'vp')), (4, ('Swap', 'mp', 'vp', 'xp')),
                (2, ('Sm',))]),
    'T0b': (2, [(5, ('F<=', 'vp')), (8, ('2M', 'z0', 'bp')), (12, ('Swap', 'm0', 'vp', 'xp')),
                (8, ('Swap', 'mp', 'vp', 'xp')), (4, ('Sm',))]),
    'B23': (2, [(4, ('F<=', 'mp')), (3, ('F<=', 'vp')), (8, ('2M', 'z0', 'bp')),
                (8, ('2M', 'z1', 'bp')), (28, ('Swap', 'm0', 'vp', 'xp'))]),
    'B24': (2, [(16, ('F<=', 'mp')), (21, ('F<=', 'vp')), (32, ('2M', 'z0', 'bp')),
                (32, ('2M', 'z1', 'bp')), (8, ('2M', 'b1', 'xp')),
                (108, ('Swap', 'm0', 'vp', 'xp')), (8, ('Sm',))]),
    'T1': (2, [(8, ('F<=', 'bh')), (6, ('F<=', 'bp')), (8, ('F<=', 'h')), (29, ('F<=', 'vp')),
               (8, ('2M', 'z0', 'bp')), (48, ('2M', 'h', 'bp')), (16, ('2M', 'bh', 'bp')),
               (48, ('Swap', 'h', 'l', 'z0')), (8, ('Swap', 'h', 'l', 'bp')),
               (32, ('Swap', 'mh', 'h', 'l')), (116, ('Swap', 'm0', 'vp', 'xp')), (28, ('Sm',))]),
    'T2': (2, [(4, ('F<=', 'bp')), (17, ('F<=', 'vp')), (16, ('F<=', 'z0')),
               (16, ('2M', 'z0', 'bp')), (16, ('2M', 's', 'bp')), (16, ('Swap', 's', 'l', 'z0')),
               (20, ('Swap', 's', 'l', 'bp')), (16, ('Swap', 'X', 's', 'z0')),
               (16, ('Swap', 'R', 's', 'z0')), (68, ('Swap', 'm0', 'vp', 'xp')), (24, ('Sm',))]),
    'T3': (2, [(4, ('F<=', 'bp')), (25, ('F<=', 'vp')), (48, ('2M', 'z0', 'bp')),
               (12, ('Swap', 's', 'l', 'bp')), (80, ('Swap', 'l', 'z0', 't1')),
               (100, ('Swap', 'm0', 'vp', 'xp')), (16, ('Swap', 'mp', 'vp', 't2')),
               (96, ('Swap', 't2', 'z0', 'l')), (16, ('Swap', 't2', 'z0', 's')),
               (64, ('Swap', 't2', 'z0', 't1')), (16, ('Swap', 't2', 'z0', 'xp')), (20, ('Sm',))]),
    'T4': (1, [(7, ('F<=', 'mp')), (8, ('F<=', 'vp')), (6, ('2M', 'bp', 's')), (15, ('2M', 'bp', 'z0')),
               (5, ('Swap', 's', 'l', 'bp')), (6, ('Swap', 'R', 's', 'l')), (6, ('Swap', 'X', 's', 'l')),
               (6, ('Swap', 'R', 's', 'X')), (6, ('Swap', 'X', 's', 'R')), (4, ('Swap', 'R', 's', 't1')),
               (4, ('Swap', 'R', 's', 't2')), (4, ('Swap', 'X', 's', 't1')), (4, ('Swap', 'X', 's', 't2')),
               (8, ('Swap', 'l', 'z0', 't1')), (8, ('Swap', 'l', 'z0', 't2')),
               (46, ('Swap', 'm0', 'vp', 'xp')), (11, ('Swap', 't1', 'z0', 'l')),
               (11, ('Swap', 't2', 'z0', 'l')), (3, ('Swap', 't1', 'z0', 's')), (3, ('Swap', 't2', 'z0', 's')),
               (1, ('Swap', 't1', 'z0', 'R')), (1, ('Swap', 't1', 'z0', 'X')), (1, ('Swap', 't2', 'z0', 'R')),
               (1, ('Swap', 't2', 'z0', 'X')), (3, ('Swap', 't1', 'z0', 't2')), (3, ('Swap', 't2', 'z0', 't1')),
               (3, ('Swap', 't1', 'z0', 'bp')), (3, ('Swap', 't2', 'z0', 'bp')), (13, ('Sm',))]),
}

# Claimed in gemini_s39_ufin_report.md Table 3.2.
CLAIMED = {  # mode: (profiles, terms, U_core, c_S, diam, cap)
    'T0a': (14, 4, 10, 2, 4, 318), 'T0b': (48, 5, 46, 4, 5, 892), 'B23': (66, 5, 78, 0, 5, None),
    'B24': (156, 7, 350, 8, 6, None), 'T1': (312, 12, 518, 28, 7, 11379),
    'T2': (972, 11, 358, 24, 6, 6265), 'T3': (6044, 12, 710, 20, 6, 10361), 'T4': (6044, 29, 315, 13, 6, 9645),
}
CLAIMED_BAD4 = {'T0a': 683, 'T0b': 1668, 'B23': 1138, 'B24': 7616}


def local_system(mode):
    """Tree, ownership (buyer, other end), marked sites, descent-checked sites, free labels."""
    edges = [('l', 'm0'), ('m0', 'vp'), ('vp', 'mp'), ('mp', 'bp'), ('vp', 'xp')]
    own = {('m0', 'l'), ('m0', 'vp'), ('mp', 'vp'), ('mp', 'bp')}
    marked = {'l', 'm0', 'vp', 'mp', 'bp'}
    desc = ['vp']
    if mode == 'T0b':
        edges += [('l', 'z0')]
    elif mode == 'B23':
        edges += [('l', 'z0'), ('l', 'z1')]
    elif mode == 'B24':
        edges += [('l', 'z0'), ('l', 'z1'), ('l', 'm1'), ('m1', 'b1')]
        own |= {('m1', 'l'), ('m1', 'b1')}
        marked |= {'m1', 'b1'}
    elif mode == 'T1':
        edges += [('l', 'z0'), ('l', 'h'), ('h', 'mh'), ('mh', 'bh')]
        own |= {('h', 'l'), ('mh', 'h'), ('mh', 'bh')}
        marked |= {'h', 'mh', 'bh'}
    elif mode == 'T2':
        edges += [('l', 'z0'), ('l', 's'), ('s', 'X'), ('s', 'R')]
        own |= {('s', 'l'), ('X', 's'), ('R', 's')}
        marked |= {'z0'}            # z0 in V(F) with d_dir(z0) <= 4
        desc += ['s']
    elif mode in ('T3', 'T4'):
        edges += [('l', 's'), ('s', 'X'), ('s', 'R'), ('l', 'z0'), ('z0', 't1'), ('z0', 't2')]
        own |= {('s', 'l'), ('X', 's'), ('R', 's'), ('l', 'z0')}
        own |= {('z0', 't1'), ('t2', 'z0')} if mode == 'T3' else {('t1', 'z0'), ('t2', 'z0')}
        desc += ['s', 'z0']
    nodes = sorted({x for e in edges for x in e})
    return nodes, edges, own, marked, desc


def enumerate_profiles(mode, explicit_m=None):
    """All label profiles of the compressed (explicit_m=None) or explicit multi-mark system."""
    nodes, edges, own, marked, desc = local_system(mode)
    adj = adj_of(nodes, edges)
    out = []
    extra_names = {'T0a': [], 'T0b': ['z0'], 'B23': ['z0', 'z1'], 'B24': ['z0', 'z1', 'e'],
                   'T1': ['z0', 'h', 'f'], 'T2': ['z0', 'sg', 'xs', 'rs'],
                   'T3': ['sg', 'xs', 'rs', 'zt', 't1s', 't2s'],
                   'T4': ['sg', 'xs', 'rs', 'zt', 't1s', 't2s']}[mode]
    doms = {'z0': TERN, 'z1': TERN, 'e': SIGN, 'h': TERN, 'f': SIGN, 'sg': TERN, 'xs': TERN,
            'rs': TERN, 'zt': TERN, 't1s': TERN, 't2s': TERN}
    if mode in ('B23', 'B24'):
        bits = [None]
    elif explicit_m is None:
        bits = [0, 1]
    else:
        bits = list(product((-2, 2), repeat=explicit_m))
    for a, b, c in product(SIGN, SIGN, TERN):
        for vals in product(*[doms[n] for n in extra_names]):
            v = dict(zip(extra_names, vals))
            p = {'l': 0, 'm0': a, 'vp': 2 * a, 'mp': 2 * a + b, 'bp': 2 * a + 2 * b, 'xp': 2 * a + c}
            if 'z0' in v:
                p['z0'] = v['z0']
            if 'z1' in v:
                p['z1'] = v['z1']
            if mode == 'B24':
                p['m1'] = v['e']
                p['b1'] = 2 * v['e']
            if mode == 'T1':
                p['h'] = v['h']
                p['mh'] = v['h'] + v['f']
                p['bh'] = v['h'] + 2 * v['f']
            if mode in ('T2', 'T3', 'T4'):
                p['s'] = v['sg']
                p['X'] = v['sg'] + v['xs']
                p['R'] = v['sg'] + v['rs']
            if mode in ('T3', 'T4'):
                p['z0'] = v['zt']
                p['t1'] = v['zt'] + v['t1s']
                p['t2'] = v['zt'] + v['t2s']
            # descent at every fully-modelled non-hub site
            if not all(any(p[n] < p[x] for n in adj[x]) for x in desc):
                continue
            for bit in bits:
                q = dict(p)
                if mode == 'B23':
                    q['delta'], q['fb'] = 0, ()
                elif mode == 'B24':
                    q['delta'], q['fb'] = (1 if q['m1'] == -1 else 0), ()
                elif explicit_m is None:
                    q['delta'], q['fb'] = bit, None
                else:
                    q['fb'] = bit
                    q['delta'] = 1 if -2 in bit else 0
                # descent at the hub l (tree neighbours or the other marks)
                if not (any(q[n] < 0 for n in adj['l']) or q['delta'] == 1):
                    continue
                out.append(q)
    return nodes, edges, own, marked, adj, out


def swap_bound(g, k, p, adj, d_old_g, d_new_g, girth=8):
    """Least available upper bound on the distance change of g when gk is replaced (codex rule,
    bstar_endgame.md l.45, plus the hub's retained-descent bit)."""
    fg = p[g]
    ub = d_new_g[k] - 1                                   # detour to k minus one
    retained = p[k] >= fg or any(p[n] < fg for n in adj[g] if n != k)
    if g == 'l' and p['delta'] == 1:
        retained = True
    if retained and ub > 0:
        ub = 0
    for j, dn in d_new_g.items():
        if j == g:
            continue
        d = d_old_g[j]
        rel = p[j] - fg
        if rel < min(d, girth - d):                       # old shortest suffix from j avoids g
            if dn + rel < ub:
                ub = dn + rel
    return ub


def run_cert(mode, mults=None, explicit_m=None):
    gap, cert = CERTS[mode]
    if mults is not None:
        cert = [(mm, sp) for mm, (_, sp) in zip(mults, cert)]
    nodes, edges, own, marked, adj, profs = enumerate_profiles(mode, explicit_m)
    dist = {x: bfs(adj, x) for x in nodes}
    diam = max(max(d.values()) for d in dist.values())
    stats = {'U': 0, 'cS': 0, 'tl': 0, 'tm0': 0, 'tmp': 0, 'tmh': 0, 'tz0': 0, 'e2m': 0}
    legal = True
    pre = []
    for mult, sp in cert:
        kind = sp[0]
        if kind == 'Swap':
            g, k, tgt = sp[1], sp[2], sp[3]
            legal &= (g, k) in own and 2 <= dist[g][tgt] <= 6
            new_edges = [e for e in edges if set(e) != {g, k}] + [(g, tgt)]
            dn = bfs(adj_of(nodes, new_edges), g)
            legal &= k in dn
            pre.append((mult, sp, dn))
            stats['U'] += mult * (dn[k] - 1)
        elif kind == 'F>=':
            stats['U'] += mult * dist['l'][sp[1]]
            stats['tl'] += mult
            pre.append((mult, sp, None))
        elif kind == 'F<=':
            legal &= sp[1] in marked
            stats['U'] += mult * dist['l'][sp[1]]
            key = {'m0': 'tm0', 'vp': 'tmp', 'mp': 'tmp', 'bp': 'tmp', 'h': 'tmh', 'mh': 'tmh',
                   'bh': 'tmh', 'z0': 'tz0'}[sp[1]]
            stats[key] += mult
            pre.append((mult, sp, None))
        elif kind == '2M':
            stats['U'] += mult * (1 + min(dist['l'][sp[1]], dist['l'][sp[2]]))
            stats['tl'] += mult
            stats['e2m'] += mult
            pre.append((mult, sp, None))
        else:
            stats['cS'] += mult
            pre.append((mult, sp, None))
    vals = []                                              # vals[i][j]: row i at profile j
    for mult, sp, dn in pre:
        kind = sp[0]
        row = []
        for p in profs:
            if kind == 'F>=':
                v = p[sp[1]]
            elif kind == 'F<=':
                v = -p[sp[1]]
            elif kind == '2M':
                v = 1 + min(p[sp[1]], p[sp[2]])
            elif kind == 'Swap':
                v = swap_bound(sp[1], sp[2], p, adj, dist[sp[1]], dn)
            elif p['fb'] is None:                          # compressed S_m(bp): hat-S_m
                fbp = p['bp']
                v = -4 if ((fbp == 4 and p['delta'] == 1) or (fbp == -4 and p['delta'] == 0)) else 0
            elif p['fb'] == ():                            # B24: exact S_1 for the explicit mark m1
                v = 2 - abs(p['bp'] - p['b1'])
            else:                                          # explicit S_m(bp)
                v = sum(2 - abs(p['bp'] - fbr) for fbr in p['fb'])
            row.append(v)
        vals.append(row)
    cols = [sum(cert[i][0] * vals[i][j] for i in range(len(cert))) for j in range(len(profs))]
    return {'gap': gap, 'n': len(profs), 'terms': len(cert), 'diam': diam, 'legal': legal,
            'max': max(cols), 'stats': stats, 'vals': vals, 'cols': cols}


def heavy_cap(mode, gap, st):
    """Per-hub averaged Lemma 3.1 accounting (derived independently, see FULL_PROOF_AUDIT.md s.4.2).
    Hub classes: H_0 (d_dir=0, d_F=d>=5, m/k(l)<=2), H_1 (d_F=d-1>=4, m/k<=3/2), H_2^+ (d_F=d-2>=3, m/k<=1).
    Each mark has 2 endpoints (multiplicity 2); sum of mark errors <= 6 D^2 (PBC-1);
    sum of atoms <= mult/4 D^2 (D>=2); sum over hubs of eps terms <= 2P eps (..) <= 5 D^2 (..)."""
    ratio, inv_dF = {'T0a': (Fr(2), Fr(1, 5)), 'T0b': (Fr(3, 2), Fr(1, 4))}.get(mode, (Fr(1), Fr(1, 3)))
    G, U, cS = gap, st['U'], st['cS']
    kmin = 2                                                     # k(l) >= d - 3 >= 2
    at_l = Fr(G + U + st['tm0'], kmin) + 2 * cS * ratio + (G + U + 3 * cS) + st['tl'] * inv_dF
    at_mp = Fr(G + U + st['tmp'], kmin) + 3 * cS * ratio
    at_mh = Fr(G + U + st['tmh']) if mode == 'T1' else Fr(0)     # one chosen mark per tail h
    at_z0 = Fr(4 * st['tz0']) if mode == 'T2' else Fr(0)         # <= 4 hub arcs into z0 (d_dir <= 4)
    marks = 2 * (at_l + at_mp + at_mh + at_z0)                   # x2: each mark has two endpoints
    atoms = {'T0a': 2, 'T0b': 2, 'T1': 2, 'T2': 3, 'T3': 6, 'T4': 6}[mode]   # l, vp (+s) (+z0 x 2|3)
    eps = 5 * (st['e2m'] * inv_dF + 2 * cS)
    return ceil_fr(Fr(6 * marks + Fr(atoms * (G + U), 4) + eps, G))


def bad4_cap(gap, st, dF, m):
    G, U, cS = gap, st['U'], st['cS']
    marks = 2 * (G + U + 2 * cS * m + st['tl']) + 2 * (dF - 1) * (G + U + 3 * cS) \
        + 2 * (G + U + 3 * cS * m + st['tmp'])
    return ceil_fr(Fr(6 * marks + Fr((dF + 1) * (G + U), 4) + Fr(5, 2) * (st['e2m'] + 2 * cS * m), G))


def section_A():
    print("Section A: 1-bit local-tree Farkas engine (independent)")
    caps = {}
    for mode in ('T0a', 'T0b', 'B23', 'B24', 'T1', 'T2', 'T3', 'T4'):
        r = run_cert(mode)
        cn, ct, cu, cs, cd, ccap = CLAIMED[mode]
        check('A', mode + ' max column = -gap', r['max'] == -r['gap'], "max=%d gap=%d" % (r['max'], r['gap']))
        check('A', mode + ' swaps owned & 2<=d<=6, F<= on marked', r['legal'])
        check('A', mode + ' tree diameter <= 7 < girth 8', r['diam'] <= 7 and r['diam'] == cd, "diam=%d" % r['diam'])
        check('A', mode + ' profile count matches report', r['n'] == cn, "n=%d claimed=%d" % (r['n'], cn))
        check('A', mode + ' term count / U_core / c_S match report',
              (r['terms'], r['stats']['U'], r['stats']['cS']) == (ct, cu, cs),
              str((r['terms'], r['stats']['U'], r['stats']['cS'])))
        if mode in ('T0a', 'T0b', 'T1', 'T2', 'T3', 'T4'):
            caps[mode] = heavy_cap(mode, r['gap'], r['stats'])
            check('A', mode + ' heavy-hub cap re-derived', caps[mode] == ccap, "cap=%d claimed=%d" % (caps[mode], ccap))
        if mode in CLAIMED_BAD4:
            dF, m = {'T0a': (4, 3), 'T0b': (3, 2), 'B23': (1, 0), 'B24': (2, 1)}[mode]
            b = bad4_cap(r['gap'], r['stats'], dF, m)
            caps['bad4_' + mode] = b
            check('A', mode + ' bad4 piece re-derived', b == CLAIMED_BAD4[mode], "b=%d claimed=%d" % (b, CLAIMED_BAD4[mode]))
        # sharpness (informational): which single multipliers can be lowered without breaking the cert
        gap = r['gap']
        cert = CERTS[mode][1]
        slack_terms = []
        for i in range(r['terms']):
            t = 0
            while t < cert[i][0] and max(cj - (t + 1) * vij for cj, vij in zip(r['cols'], r['vals'][i])) <= -gap:
                t += 1
            if t:
                slack_terms.append((cert[i][1], cert[i][0], t))
        caps['slack_' + mode] = slack_terms
        check('A', mode + ' at least one term is tight (single -1 tamper can break it)', len(slack_terms) < r['terms'])
        if slack_terms:
            print("  %s non-minimal terms (term, mult, removable): %s" % (mode, slack_terms))
        print("  %-3s profiles=%5d terms=%2d gap=%d diam=%d U_core=%3d c_S=%2d max=%d" %
              (mode, r['n'], r['terms'], r['gap'], r['diam'], r['stats']['U'], r['stats']['cS'], r['max']))
    caps['bad4'] = sum(caps['bad4_' + mm] for mm in CLAIMED_BAD4)
    caps = {kk: vv for kk, vv in caps.items() if not kk.startswith('slack_')} | {'_slack': {
        kk: vv for kk, vv in caps.items() if kk.startswith('slack_')}}
    check('A', 'bad4 total 11,105 D^2', caps['bad4'] == 11105, str(caps['bad4']))
    # structural tamper: a swap at tree distance 7 must be rejected by the girth guard
    nodes, edges, own, marked, desc = local_system('T1')
    dist = {x: bfs(adj_of(nodes, edges), x) for x in nodes}
    check('A', 'T1 contains a distance-7 pair (bh,bp) that the guard must reject', dist['bh']['bp'] == 7)
    print("  caps: " + ", ".join("%s=%d" % (k, v) for k, v in sorted(caps.items()) if k != '_slack'))
    return caps


# =====================================================================================
# Section B -- explicit multi-mark cross-check (Lemma 3.1 Case I)
# =====================================================================================
def section_B():
    print("Section B: explicit m = 1, 2, 3 other marks (uncompressed S_m and hub descent)")
    total = 0
    for mode in ('T0a', 'T0b', 'T1', 'T2', 'T3', 'T4'):
        gap = CERTS[mode][0]
        for m in (1, 2, 3):
            r = run_cert(mode, explicit_m=m)
            total += r['n']
            check('B', '%s explicit m=%d max <= -gap' % (mode, m), r['max'] <= -gap, "max=%d" % r['max'])
    print("  explicit profiles checked: %d" % total)
    return total


# =====================================================================================
# Section C -- 24-row cubic intermediary certificate
# =====================================================================================
def section_C():
    print("Section C: 24-row cubic intermediary certificate (bstar_endgame.md l.43-51)")
    nodes = ['s', 'X', 'R', 'y', 'u', 't', 'a']
    edges = [('s', 'X'), ('s', 'R'), ('s', 'y'), ('y', 'u'), ('y', 't'), ('u', 'a')]
    own = {('X', 's'), ('R', 's'), ('s', 'y'), ('u', 'y'), ('u', 'a')}
    adj = adj_of(nodes, edges)
    dist = {x: bfs(adj, x) for x in nodes}
    terms = [(4, ('X', 's', 't')), (4, ('R', 's', 'X')), (2, ('R', 's', 't')), (6, ('s', 'y', 'a')), (6, ('s', 'y', 't'))]
    dn = {}
    legal = True
    for _, (g, k, tgt) in terms:
        legal &= (g, k) in own and 2 <= dist[g][tgt] <= 6
        dn[(g, k, tgt)] = bfs(adj_of(nodes, [e for e in edges if set(e) != {g, k}] + [(g, tgt)]), g)
    rows = []
    for X, R, y, u, t in product(TERN, TERN, SIGN, SIGN, TERN):
        if y == -1 and (X == -1 or R == -1 or {u, t} != {-1, 1}):
            continue                                   # strict fork at s->y; regular split at y
        if y == 1 and not (X == -1 or R == -1):
            continue                                   # descent at s
        if X == 1 and {R, y} != {-1, 1}:
            continue                                   # regular split for X->s at cubic head s
        if R == 1 and {X, y} != {-1, 1}:
            continue                                   # regular split for R->s
        if u == 1 and {-y, t} != {-1, 1}:
            continue                                   # regular split for u->y at cubic head y
        rows.append({'s': 0, 'X': X, 'R': R, 'y': y, 'u': y + u, 't': y + t, 'a': y + 2 * u, 'delta': 0})
    scores, alt5, alt0 = [], [], []
    for p in rows:
        sc = -4 * p['X'] - 5 * p['y']
        parts = {}
        for mult, key in terms:
            parts[key] = swap_bound(key[0], key[1], p, adj, dist[key[0]], dn[key])
            sc += mult * parts[key]
        scores.append(sc)
        alt5.append(sc - parts[('s', 'y', 'a')])
        alt0.append(sc - 6 * parts[('s', 'y', 'a')])
    check('C', '24-row: exactly 24 regular assignments', len(rows) == 24, str(len(rows)))
    check('C', '24-row: max score = -1', max(scores) == -1, str(max(scores)))
    check('C', '24-row: swaps legal', legal)
    check('C', '24-row: 6U(s,y,a) needed (5U or 0U fails)', max(alt5) > -1 and max(alt0) >= 0)
    print("  rows=%d max=%d (tamper 5U(s,y,a): %d, drop: %d)" % (len(rows), max(scores), max(alt5), max(alt0)))


# =====================================================================================
# Section D -- counting identity (Wave 36 Lemma 2.1) and the (M0) counterexample
# =====================================================================================
def classify(n, edges, buyer):
    """Exact structural counts for a graph with a single payer per edge."""
    deg = [0] * n
    k = [0] * n
    nb = [[] for _ in range(n)]
    for (x, y), b in zip(edges, buyer):
        deg[x] += 1
        deg[y] += 1
        k[b] += 1
        nb[x].append(y)
        nb[y].append(x)
    P = {v for v in range(n) if deg[v] == 2 and k[v] == 2}
    VF = {w for u in P for w in nb[u]} - P
    degF = [sum(1 for w in nb[v] if w in P) for v in range(n)]
    R = [v for v in range(n) if v not in P and v not in VF]
    z = [1 if k[v] == 0 else 0 for v in range(n)]
    m = sum(1 for v in range(n) if k[v] >= 2)
    K = sum(max(k[v] - 2, 0) for v in range(n))
    B0 = {v for v in range(n) if deg[v] == 2 and k[v] <= 1}
    F = len(VF) - len(P)
    return dict(deg=deg, k=k, P=P, VF=VF, degF=degF, R=R, z=z, m=m, K=K, B0=B0, F=F, n=n)


def identity_sides(c):
    deg, z, VF, R = c['deg'], c['z'], c['VF'], c['R']
    lhs = sum(deg[v] - 4 + 2 * z[v] for v in VF) + 2 * c['F'] + sum(deg[v] - 2 + 2 * z[v] for v in R)
    rhs = 2 * (c['m'] - len(c['P'])) + 2 * c['K']
    return lhs, rhs


def wave36_sides(c):
    deg, z, k, VF, R, B0, degF = c['deg'], c['z'], c['k'], c['VF'], c['R'], c['B0'], c['degF']
    ddir = {v: deg[v] - degF[v] for v in VF}
    V04 = [v for v in VF if deg[v] == 4 and ddir[v] == 0]
    V03 = [v for v in VF if deg[v] == 3 and ddir[v] == 0]
    Z13 = [v for v in VF if deg[v] == 3 and ddir[v] == 1 and z[v]]
    Z23 = [v for v in VF if deg[v] == 3 and ddir[v] == 2 and z[v]]
    V13p = [v for v in VF if deg[v] == 3 and ddir[v] == 1 and k[v] >= 1]
    V23p = [v for v in VF if deg[v] == 3 and ddir[v] == 2 and k[v] >= 1]
    Zoth = [v for v in VF if z[v] and (deg[v] >= 5 or (deg[v] == 4 and ddir[v] > 0))] + [v for v in R if z[v]]
    lhs = (sum(deg[v] - 4 for v in VF if deg[v] >= 5) + 2 * len(V04) + len(V03) + len(Z13) + len(Z23)
           + 2 * c['F'] + sum(1 for v in R if deg[v] == 3) + sum(deg[v] - 2 for v in R if deg[v] >= 4) + 2 * len(Zoth))
    rhs = (len(V13p) + len(V23p) + 2 * (c['m'] - len(c['P'])) + 2 * c['K']
           + sum(2 - 2 * z[v] for v in VF if v in B0))
    return lhs, rhs


def m0_sides(c, corrected):
    deg, z, k, VF, R, B0, degF = c['deg'], c['z'], c['k'], c['VF'], c['R'], c['B0'], c['degF']
    ddir = {v: deg[v] - degF[v] for v in VF}
    o0 = 0 if corrected else 2
    lhs = (sum(deg[v] - 4 + z[v] for v in VF if deg[v] >= 5) + 2 * c['F']
           + sum(1 for v in VF if z[v] and v not in B0)
           + sum(1 for v in R if deg[v] == 3 and k[v] == 1) + 3 * sum(1 for v in R if deg[v] == 3 and k[v] == 0)
           + sum(deg[v] - 2 for v in R if deg[v] >= 4 and k[v] == 1)
           + sum(deg[v] + o0 for v in R if deg[v] >= 4 and k[v] == 0)
           + sum(deg[v] - 2 for v in R if deg[v] >= 4 and k[v] >= 2))
    rhs = (sum(1 for v in VF if deg[v] == 3 and ddir[v] == 1 and k[v] >= 1)
           + sum(1 for v in VF if deg[v] == 3 and ddir[v] == 2 and k[v] >= 1)
           + 2 * (c['m'] - len(c['P'])) + 2 * c['K'] + 2 * len(B0))
    return lhs, rhs


def random_graph(rng, n, extra):
    """Random 2-connected graph: Hamiltonian cycle 0..n-1 plus `extra` random chords."""
    edges = {(v, v + 1) for v in range(n - 1)} | {(0, n - 1)}
    tries = 0
    while len(edges) < n + extra and tries < 50 * (extra + 1):
        tries += 1
        x, y = rng.randint(0, n - 1), rng.randint(0, n - 1)
        if x != y and (min(x, y), max(x, y)) not in edges:
            edges.add((min(x, y), max(x, y)))
    return sorted(edges)


def section_D():
    print("Section D: counting identity (Wave 36 Lemma 2.1) and (M0) of Wave 39")
    # K5 counterexample: vertex 0 buys nothing; 1..4 each buy their edge to 0; K4 on 1..4 with
    # out-degrees (2,2,1,1): k = (0,3,3,2,2), m = 4, P = 0, K = 2.
    edges = [(0, 1), (0, 2), (0, 3), (0, 4), (1, 2), (1, 3), (2, 3), (2, 4), (3, 4), (1, 4)]
    buyer = [1, 2, 3, 4, 1, 1, 2, 2, 3, 4]
    c = classify(5, edges, buyer)
    il, ir = identity_sides(c)
    pl, pr = m0_sides(c, corrected=False)
    cl, cr = m0_sides(c, corrected=True)
    k5 = (il, ir, pl, pr, cl, cr)
    check('D', 'K5 example: k = (0,3,3,2,2), m=4, P=0, K=2', (c['k'], c['m'], len(c['P']), c['K']) == ([0, 3, 3, 2, 2], 4, 0, 2))
    check('D', 'K5 example: exact identity holds (12 = 12)', il == ir == 12, "%d %d" % (il, ir))
    check('D', 'K5 example: printed (M0) FAILS (14 > 12)  [expected failure]', pl == 14 and pr == 12 and pl > pr)
    check('D', 'K5 example: corrected (M0) (R>=4^(0) coefficient deg) holds', cl <= cr, "%d %d" % (cl, cr))
    # random graphs: identity (two forms) always; corrected (M0) always; printed (M0) fails sometimes
    rng = LCG(20261209)
    fails_printed = 0
    trials = 0
    for it in range(4000):
        n = rng.randint(4, 16)
        if it % 4 == 3:                                  # dense, vertex 0 a zero-buyer
            g = random_graph(rng, n, 2 * n)
            buyer = [e[1] if e[0] == 0 else e[rng.randint(0, 1)] for e in g]
        else:                                            # sparse: many degree-2 sites and marks
            g = random_graph(rng, n, rng.randint(0, n))
            buyer = [e[rng.randint(0, 1)] for e in g]
        c = classify(n, g, buyer)
        trials += 1
        a, b = identity_sides(c)
        a2, b2 = wave36_sides(c)
        cl, cr = m0_sides(c, corrected=True)
        pl, pr = m0_sides(c, corrected=False)
        if not (a == b and a2 == b2 and cl <= cr):
            check('D', 'random identity / corrected (M0)', False, str((n, g, buyer)))
            break
        if pl > pr:
            fails_printed += 1
    check('D', 'exact identity (both forms) + corrected (M0) on %d random oriented graphs' % trials, True)
    check('D', 'printed (M0) violated on some random graphs too  [expected failure]', fails_printed > 0, str(fails_printed))
    print("  K5: identity %d=%d, printed (M0) %d>%d, corrected %d<=%d; random: printed (M0) violated in %d/%d" %
          (k5 + (fails_printed, trials)))


# =====================================================================================
# Section E -- Subforest Contraction
# =====================================================================================
def section_E():
    print("Section E: Subforest Contraction |A_rem| <= F + sum_{H_core} (deg_F - 1)")
    def slack_of(n, edges, typ):
        adj = adj_of(range(n), edges)
        act = [v for v in range(n) if adj[v]]                # V(F) sites have deg_F >= 1
        arem = [v for v in act if typ[v] == 'A' and len(adj[v]) == 2
                and all(typ[w] in ('L', 'H') for w in adj[v])]
        comps, seen = 0, set()
        for v in act:
            if v not in seen:
                comps += 1
                seen |= set(bfs(adj, v))
        hsum = sum(len(adj[v]) - 1 for v in act if typ[v] == 'H')
        return comps + hsum - len(arem), comps, hsum, len(arem)

    rng = LCG(777)
    worst = None
    for _ in range(3000):
        n = rng.randint(2, 40)
        edges = [(rng.randint(0, v - 1), v) for v in range(1, n)]
        edges = [e for e in edges if rng.randint(0, 5) > 0]   # cut some edges: a forest
        adj = adj_of(range(n), edges)
        typ = []                                              # L = V_3^(4) leaf, A = A_0 site, H = H_core
        for v in range(n):
            if len(adj[v]) == 1 and rng.randint(0, 2) > 0:
                typ.append('L')
            elif len(adj[v]) == 2 and rng.randint(0, 2) > 0:
                typ.append('A')
            else:
                typ.append(rng.choice(['H', 'H', 'O']))
        s = slack_of(n, edges, typ)[0]
        worst = s if worst is None else min(worst, s)
        if s < 0:
            check('E', 'subforest contraction', False, str((n, edges, typ)))
            return
    check('E', 'Subforest Contraction on 3000 random typed forests (min slack >= 0)', worst >= 0, str(worst))
    s, comps, hsum, na = slack_of(3, [(0, 1), (1, 2)], ['L', 'A', 'L'])
    check('E', 'path L-A-L: |A_rem| = 1 = F, slack 0 (the +F term is necessary)', (s, comps, hsum, na) == (0, 1, 0, 1))
    print("  min slack over random forests = %d; L-A-L slack = %d" % (worst, s))


# =====================================================================================
# Section F -- 5-row Stage-A collapse and Stage-B absorption
# =====================================================================================
def section_F():
    print("Section F: 5-row Stage-A collapse [1,1,1,1/4,1/4] and M = 24 absorption")
    q = Fr(1, 4)
    ok_all = True
    for corrected in (False, True):
        o0 = 0 if corrected else 2
        coef = {}
        # arcs out of R_3^(1) (one per vertex): Stage-A1 +1; V23 -1 (to V23); H2a -1 (to H2);
        # H2b +1/4 (to H2); 24-row +2/4 (to V23), -1/4 (into J)
        coef['J->V23'] = 1 - 1 + 2 * q
        coef['J->H2'] = 1 - 1 + q
        coef['J->J'] = 1 - q
        coef['J->O'] = Fr(1)
        coef['J->oth'] = Fr(1)
        coef['R3_0'] = Fr(3)
        coef['F'] = Fr(1)
        coef['Z_F'] = Fr(1)
        coef['Hgood_surplus'] = 1 - q * Fr(5, 2)
        lin = {}
        for d in range(4, 41):
            o1 = (d - 2) - q * (d - 1)
            lin[('O1->V23', d)] = o1 - 1
            lin[('O1->H2', d)] = o1 - 1
            lin[('O1->J', d)] = o1 - q
            lin[('O1->oth', d)] = o1
            lin[('O0', d)] = (d + o0) - q * d
            lin[('O2', d)] = (d - 2) - q * (d - 2)
        allc = list(coef.values()) + list(lin.values())
        label = 'corrected' if corrected else 'printed'
        ok = check('F', 'LHS_A coefficients >= 1/4 on every class (%s (M0))' % label, min(allc) >= q, str(min(allc)))
        # Stage-B: Q_B coefficient per class (substituting V23_split, H2a, H2b, s^par, e^in)
        need = {'J->V23': 2, 'J->H2': 1, 'J->J': 1, 'J->O': 1, 'J->oth': 1, 'R3_0': 0, 'F': 1, 'Z_F': 1,
                'Hgood_surplus': Fr(5, 2)}
        M = 24
        okB = all(need[c] <= M * coef[c] for c in need)
        for (cls, d), v in lin.items():
            nd = {'O1->V23': d + 1, 'O1->H2': d + 1, 'O1->J': d, 'O1->oth': d, 'O0': d, 'O2': d - 2}[cls]
            okB &= nd <= M * v
        ok &= check('F', 'Q_B <= 24 LHS_A on every class, d = 4..40 (%s (M0))' % label, okB)
        ok_all &= ok
    # the report's sharper-looking M = 24 is not tight under this accounting: M = 20 also works
    print("  min LHS_A coefficient = 1/4 (R_3^(1)->H_2 arcs; R_>=4^(1)->V23/H2 at d=4); M=24 absorbs; "
          "R_>=4^(0) coefficient 3d/4 (corrected) instead of 3d/4+2")
    return ok_all


# =====================================================================================
# Section G -- Step-4 constants and the gap_packing crossover
# =====================================================================================
def section_G(caps):
    print("Section G: Step-4 polynomial and J = 21 crossover")
    T0a, T0b, T1, T2, T3, T4, bad4 = (caps[x] for x in ('T0a', 'T0b', 'T1', 'T2', 'T3', 'T4', 'bad4'))
    q = Fr(1, 4)
    # error vectors (m-P, K, B0, D^2) of the five Stage-A rows
    stageA1 = (3, 2, 4, bad4 + 2 * T0a + 2 * T0b)       # 4 B0 = 2 (identity) + 2 (bad4 B0 hubs)
    v23 = (3, 1, 1, 1000)
    h2a = (2, 1, 1, T1)
    h2b = (1, 0, 2, T2 + T3 + T4)
    r24 = (2, 1, 1, 2 * 10 ** 8)
    rs = [Fr(a + b + c) + q * (d + e) for a, b, c, d, e in zip(stageA1, v23, h2a, h2b, r24)]
    check('G', 'RS_A = 35/4 (m-P) + 17/4 K + 27/4 B0 + 200,129,887/4 D^2',
          rs == [Fr(35, 4), Fr(17, 4), Fr(27, 4), Fr(200129887, 4)], str(rs))
    # m-P <= 139 D^2 + 15 D^3 sqrt N, K <= 26 D^2, B0 <= 4D <= 2 D^2
    RS_sq = rs[0] * 15
    RS_D2 = rs[0] * 139 + rs[1] * 26 + rs[2] * 2 + rs[3]
    check('G', 'RS_A <= 525/4 D^3 sqrtN + 50,033,812 D^2', (RS_sq, RS_D2) == (Fr(525, 4), 50033812))
    M = 24
    qb = [M * rs[0] + 9, M * rs[1] + 3, M * rs[2] + 8,
          M * rs[3] + 1000 + T1 + T2 + T3 + T4 + 2 * T0b + bad4 + q]
    QB_sq = qb[0] * 15
    QB_D2 = qb[0] * 139 + qb[1] * 26 + qb[2] * 2 + qb[3]
    check('G', 'Q_B <= 3,285 D^3 sqrtN + 4,803,457,489/4 D^2', (QB_sq, QB_D2) == (3285, Fr(4803457489, 4)))
    # P <= D Q_B + 2|Z_F\B0| + 2(m-P) + 2 B0 + 1, |Z_F\B0| <= RS_A, D^3 <= D^4/2, D^2 <= D^3/2, 1 <= D^2/4
    P_sq = QB_sq + (2 * RS_sq + 30) * Fr(1, 2)
    P_D3 = QB_D2 + (2 * RS_D2 + 2 * 139 + 4 + q) * Fr(1, 2)
    check('G', 'P <= 13,725/4 D^4 sqrtN + 10,007,186,603/8 D^3', (P_sq, P_D3) == (Fr(13725, 4), Fr(10007186603, 8)))
    N_sq = 45 * P_sq
    N_D4 = 31280 + 45 * P_D3
    A8, A4 = ceil_fr(N_sq * N_sq), ceil_fr(2 * N_D4)
    check('G', 'N <= 23,841,290,040 D^8 + 112,580,911,844 D^4', (A8, A4) == (23841290040, 112580911844), str((A8, A4)))
    check('G', 'P <= 9 branch: 31,280 D^4 + 405 <= polynomial at D=2', 31280 * 16 + 405 <= A8 * 256 + A4 * 16)

    def ratio_ok(J):
        lhs = 2 ** J * 3 ** (J * (J - 1) // 2)
        DJ = 78 * 3 ** J
        return lhs, A8 * DJ ** 8 + A4 * DJ ** 4

    l21, r21 = ratio_ok(21)
    l20, r20 = ratio_ok(20)
    check('G', 'J = 21: 2^21 3^210 > 7 x poly(78 3^21) and < 8 x', 7 * r21 < l21 < 8 * r21)
    check('G', 'J = 20 fails (poly exceeds packing bound)  [expected failure]', l20 < r20)
    check('G', 'packing/poly ratio increases for J >= 8 (factor 2 3^J vs <= 3^8)', all(2 * 3 ** J > 3 ** 8 for J in range(8, 60)))
    Dmax = 78 * 3 ** 20
    Nmax = A8 * Dmax ** 8 + A4 * Dmax ** 4
    check('G', 'D <= 78 3^20 = 271,969,183,278', Dmax == 271969183278)
    check('G', 'N < 2^339 (bit length exactly 339)', Nmax.bit_length() == 339)
    print("  A8=%d A4=%d  J=21 margin=%d  Dmax=%d  bits(Nmax)=%d" % (A8, A4, l21 // r21, Dmax, Nmax.bit_length()))
    return A8, A4


# =====================================================================================
# Section H -- gap_packing iteration arithmetic
# =====================================================================================
def section_H():
    print("Section H: gap_packing.md integer iteration")
    k = 8
    ok = True
    prod_lb = 1
    for i in range(0, 40):
        ok &= 2 * k == 17 * 3 ** i - 1                   # k_i = (17 3^i - 1)/2
        R = 2 * k + 1
        ok &= R >= k + 2                                  # R_i >= k_i + 2
        ok &= R - k - 1 == k                              # A(R_i,k_i) >= k_i b_{k_i}
        ok &= Fr(k, 4) >= 2 * 3 ** i                      # growth factor k_i/4 >= 2 3^i
        ok &= 4 * R + 6 == 8 * k + 10 and 8 * k + 10 <= 78 * 3 ** i
        prod_lb *= 2 * 3 ** i
        ok &= prod_lb == 2 ** (i + 1) * 3 ** ((i + 1) * i // 2)
        k = 3 * k + 1
    check('H', 'k_i=(17 3^i-1)/2, R_i=2k_i+1, factor >= 2 3^i, D <= 8k_j+10 <= 78 3^j, N >= 2^j 3^(j(j-1)/2)', ok)
    # majority-ball step: D <= 4R - 2 + 4p, so p <= 2 is used to get D > 4R + 6 => masses <= 1/2,
    # and p|B| >= A/2 => |B| >= A/4 also uses p <= 2.
    check('H', 'p <= 2 used twice: 4R-2+4p <= 4R+6 and A/(2p) >= A/4 exactly at p = 2',
          4 * 2 - 2 == 6 and Fr(1, 2 * 2) == Fr(1, 4))


# =====================================================================================
# Section I -- auxiliary constants used by the chain
# =====================================================================================
def section_I():
    print("Section I: auxiliary constants")
    # orientation estimate 1/4 <= (5/2) eta_i + eta_u + 6 mu(y); marks twice per role; sum eta <= 6 D^2;
    # sum mu <= 1 <= D^2/4 for D >= 2.
    orient = 4 * (Fr(5, 2) * 2 * 6 + 2 * 6 + Fr(6, 4))
    check('I', 'orientation estimate: #leaves <= 174 D^2 < 10^3 D^2', orient == 174 and orient < 1000)
    # orientation derivation: p_st <= 1/4 + 5/2 eta_u + 2 mu(t) and p_st >= 1/2 - eta_v - 4 mu(t)
    check('I', 'orientation algebra: (1) with p_e >= 1/2-eta, tau_s - tau_u >= -eta gives 1/4 + 5/2 eta',
          1 - Fr(3, 2) * Fr(1, 2) == Fr(1, 4) and Fr(3, 2) + 1 == Fr(5, 2))
    # 24-row bookkeeping: mean >= -9H, regular max -1 on mass >= 1 - 100H, |score| < 500
    check('I', '24-row: 1 <= (9 + 100 + 500*100) H <= 10^6 H', 9 + 100 + 500 * 100 < 10 ** 6)
    check('I', '24-row: sum H <= 4*6 D^2 + 2 <= 24.5 D^2, (24.5) 10^6 < 10^8', (24 + Fr(2, 4)) * 10 ** 6 < 10 ** 8)
    # |score| < 500: route bounds below 20 in absolute value, swap coefficients sum 22, labels 4+5
    check('I', '24-row: |score| <= 4+5 + 22*20 < 500', 4 + 5 + 22 * 20 < 500)
    # m - P <= (L^2+2) g + 4K + 24 D^2 with L = 2D-1, g <= 1 + 3 D sqrt(m) <= 1 + 3 D sqrt(N), K <= 26 D^2
    ok = True
    for D in range(2, 200):
        L = 2 * D - 1
        ok &= L * L + 2 <= 4 * D * D
        ok &= 4 * D * D + 4 * 26 * D * D + 24 * D * D <= 139 * D * D       # constant part 132 D^2
        ok &= 4 * D * D * 3 * D <= 15 * D ** 3                              # sqrt part 12 D^3
    check('I', 'm-P <= 12 D^3 sqrtN + 132 D^2 <= 15 D^3 sqrtN + 139 D^2 (D=2..199)', ok)
    # codex s.9 mixed degree: m <= 120 D^2 sqrt m + 584 D^4 + 11P + 11/2 B0 ...
    # components: Y <= 64 D^2 sqrt m + 298 D^4 + 6P + 3B0; m <= 5/2 K + 3/2 Y + 2P + B0 + 2D(K+2+3g+2D gamma)
    check('I', 'codex s.9: 3/2 * 6P + 2P = 11P and 3/2 * 3 B0 + B0 = 11/2 B0',
          Fr(3, 2) * 6 + 2 == 11 and Fr(3, 2) * 3 + 1 == Fr(11, 2))
    ok = True
    for D in range(2, 400):
        # m <= m/2 + 7200 D^4 + 584 D^4 + 11P + 11/2 B0 -> m <= 15568 D^4 + 22P + 11 B0
        # N <= 2m + 2K + P + B0 <= 31136 D^4 + 52 D^2 + 45 P + 23 B0
        ok &= 31136 * D ** 4 + 52 * D ** 2 <= 31188 * D ** 4
        ok &= 31188 * D ** 4 + 23 * 4 * D <= 31280 * D ** 4                  # B0 <= 4D
    check('I', 'codex s.9: N <= 31188 D^4 + 45P + 23 B0 <= 31280 D^4 + 45P (B0 <= 4D, D=2..399)', ok)
    check('I', 'codex s.9: 120 D^2 sqrt m <= m/2 + 7200 D^4 (AM-GM: 2*120^2/4... = 7200)', Fr(120 * 120, 2) == 7200)
    # PBC-2M: eps = 2D^2/(P-2), 2 P eps <= 5 D^2 iff P >= 10
    check('I', 'PBC-2M: 2P * 2/(P-2) <= 5 iff P >= 10', all((Fr(4 * P, P - 2) <= 5) == (P >= 10) for P in range(3, 500)))
    # B0 bound: weight >= alpha/(4D-4) > W/(4D-4) => |B0| < 4D - 4
    check('I', 'B_0: deletion increase <= (2D-3) mu(S\\v) + (2D-1) mu(v) <= (4D-4) mu(v)',
          all((2 * D - 3) + (2 * D - 1) == 4 * D - 4 for D in range(2, 100)))
    # PBC-1: sum X_u <= 6D^2 - 15D + 12 <= 6 D^2
    check('I', 'PBC-1: 6D^2 - 15D + 12 <= 6D^2 for D >= 1', all(-15 * D + 12 <= 0 for D in range(1, 1000)))


# =====================================================================================
# Section J -- pointwise validation of the local rules on random girth->=8 graphs
# =====================================================================================
def girth8_graph(rng, n, extra):
    """Random tree plus chords joining vertices at distance >= 7 (so girth >= 8)."""
    adj = [[] for _ in range(n)]
    for v in range(1, n):
        u = rng.randint(0, v - 1)
        adj[u].append(v)
        adj[v].append(u)
    added = 0
    tries = 0
    while added < extra and tries < 400 * (extra + 1):
        tries += 1
        x, y = rng.randint(0, n - 1), rng.randint(0, n - 1)
        if x == y or y in adj[x]:
            continue
        if bfs(adj, x).get(y, 99) >= 7:
            adj[x].append(y)
            adj[y].append(x)
            added += 1
    return adj


def is_bridgeless(adj):
    n = len(adj)
    for x in range(n):
        for y in adj[x]:
            if x < y and y not in bfs(adj, x, skip=(x, y)):
                return False
    return True


def section_J():
    print("Section J: pointwise local rules on random girth->=8 graphs (exact BFS)")
    rng = LCG(4242)
    n_swap = n_skip = n_b1 = n_bL = n_cyc = 0
    bad = []
    for gi in range(14):
        n = rng.randint(30, 52)
        adj = girth8_graph(rng, n, rng.randint(6, 14))
        dist = [bfs(adj, v) for v in range(n)]
        if any(len(dist[v]) < n for v in range(n)):
            continue
        # (1) U(g,k,tgt) swap bound on a radius-3 tree around a random centre
        for _ in range(40):
            c = rng.randint(0, n - 1)
            ball = [v for v in range(n) if dist[c][v] <= 3]
            par = {}
            for v in ball:
                if v != c:
                    par[v] = next(w for w in adj[v] if dist[c][w] == dist[c][v] - 1)
            tnodes = ball
            tedges = [(v, par[v]) for v in ball if v != c]
            tadj = adj_of(tnodes, tedges)
            tdist = {v: bfs(tadj, v) for v in tnodes}
            g = rng.choice(tnodes)
            if not tadj[g]:
                continue
            k = rng.choice(tadj[g])
            cands = [t for t in tnodes if 2 <= tdist[g][t] <= 6]
            if not cands:
                continue
            tgt = rng.choice(cands)
            ne = [e for e in tedges if set(e) != {g, k}] + [(g, tgt)]
            dn = bfs(adj_of(tnodes, ne), g)
            if k not in dn:                                  # certificates only use reconnecting swaps
                continue
            gadj = [list(a) for a in adj]
            gadj[g].remove(k)
            gadj[k].remove(g)
            gadj[g].append(tgt)
            gadj[tgt].append(g)
            dnew = bfs(gadj, g)
            for zt in range(n):
                p = {v: dist[v][zt] for v in tnodes}
                p['delta'] = 0
                ub = swap_bound(g, k, p, tadj, tdist[g], dn)
                n_swap += 1
                if dnew[zt] - dist[g][zt] > ub:
                    bad.append(('swap', gi, g, k, tgt, zt))
        # (2) two-skip lemma at a cubic head y bought by x
        cubic = [y for y in range(n) if len(adj[y]) == 3]
        for _ in range(25):
            if not cubic:
                break
            y = rng.choice(cubic)
            x = rng.choice(adj[y])
            a_, b_ = [w for w in adj[y] if w != x]
            dd = {}
            for h in (a_, b_):
                gadj = [list(r) for r in adj]
                gadj[x].remove(y)
                gadj[y].remove(x)
                gadj[x].append(h)
                gadj[h].append(x)
                dd[h] = bfs(gadj, x)
            for zt in range(n):
                ca = dd[a_][zt] - dist[x][zt]
                cb = dd[b_][zt] - dist[x][zt]
                n_skip += 1
                inS = dist[x][zt] > dist[y][zt]
                if zt == y:
                    ok = ca + cb <= 2
                elif not inS:
                    ok = ca <= 0 and cb <= 0
                else:
                    sa, sb = dist[a_][zt] - dist[y][zt], dist[b_][zt] - dist[y][zt]
                    regular = sorted((sa, sb)) == [-1, 1]
                    second = any(dist[w][zt] < dist[x][zt] for w in adj[x] if w != y)
                    ok = ca + cb <= (0 if (regular and not second) else -1)
                if not ok:
                    bad.append(('skip', gi, x, y, zt))
        # (3) bstar (1): purchase path y->s->t; y swaps ys -> yt
        for _ in range(25):
            s = rng.randint(0, n - 1)
            if len(adj[s]) < 2:
                continue
            y = rng.choice(adj[s])
            t = rng.choice([w for w in adj[s] if w != y])
            gadj = [list(r) for r in adj]
            gadj[y].remove(s)
            gadj[s].remove(y)
            gadj[y].append(t)
            gadj[t].append(y)
            dy = bfs(gadj, y)
            for zt in range(n):
                n_b1 += 1
                ch = dy[zt] - dist[y][zt]
                Se = dist[y][zt] > dist[s][zt]
                Sj = dist[s][zt] > dist[t][zt]
                ok = (ch <= -1) if (Se and Sj) else (ch <= 1 if Se else ch <= 0)
                if not ok:
                    bad.append(('b1', gi, y, s, t, zt))
        # (4) b > 1/L^2 skip: x->s->w; x replaces xs by xw: gain >= 1 on S_xs & S_sw, cost <= 1 only on
        #     S_xs & {w farther than s}, <= 0 elsewhere
        for _ in range(25):
            s = rng.randint(0, n - 1)
            if len(adj[s]) < 2:
                continue
            x = rng.choice(adj[s])
            w = rng.choice([v for v in adj[s] if v != x])
            gadj = [list(r) for r in adj]
            gadj[x].remove(s)
            gadj[s].remove(x)
            gadj[x].append(w)
            gadj[w].append(x)
            dx = bfs(gadj, x)
            for zt in range(n):
                n_bL += 1
                ch = dx[zt] - dist[x][zt]
                Sxs = dist[x][zt] > dist[s][zt]
                Ssw = dist[s][zt] > dist[w][zt]
                wfar = dist[w][zt] > dist[s][zt]
                if Sxs and Ssw:
                    ok = ch <= -1
                elif Sxs and wfar:
                    ok = ch <= 1
                else:
                    ok = ch <= 0
                if not ok:
                    bad.append(('bL', gi, x, s, w, zt))
    # (5) every edge of a 2-connected graph lies on a cycle of length <= 2D+1 (deletion detour <= 2D)
    for gi in range(300):
        n = rng.randint(4, 30)
        ed = random_graph(rng, n, rng.randint(0, n))
        adj = adj_of(range(n), ed)
        if not is_bridgeless(adj):
            continue
        D = max(max(bfs(adj, v).values()) for v in range(n))
        for x, y in ed:
            n_cyc += 1
            if bfs(adj, x, skip=(x, y))[y] > 2 * D:
                bad.append(('cyc', gi, x, y))
    check('J', 'U(g,k,l) swap bound valid on %d (deviation, target) pairs' % n_swap, n_swap > 0 and not [b for b in bad if b[0] == 'swap'])
    check('J', 'two-skip lemma (insulation.md (1)) pointwise on %d pairs' % n_skip, n_skip > 0 and not [b for b in bad if b[0] == 'skip'])
    check('J', 'bstar_counts (1) swap pointwise on %d pairs' % n_b1, n_b1 > 0 and not [b for b in bad if b[0] == 'b1'])
    check('J', 'b > 1/L^2 skip pointwise on %d pairs' % n_bL, n_bL > 0 and not [b for b in bad if b[0] == 'bL'])
    check('J', 'edge-on-cycle <= 2D+1 (deletion detour <= 2D) on %d edges' % n_cyc, not [b for b in bad if b[0] == 'cyc'])
    print("  swap-bound pairs=%d two-skip=%d bstar(1)=%d 1/L^2-skip=%d detour-edges=%d violations=%d" %
          (n_swap, n_skip, n_b1, n_bL, n_cyc, len(bad)))
    if bad:
        print("  first violations:", bad[:5])


# =====================================================================================
# Section K -- S(K_{2,3}) / S(K_{3,3}) single-edge tightness barrier (Claude Round 1)
# =====================================================================================
def subdivided_kab(a, b):
    """S(K_{a,b}): cores 0..a+b-1 (side A = 0..a-1), one relay per core pair; relays buy both edges."""
    edges, own, relays = [], {}, []
    n = a + b
    for i in range(a):
        for j in range(a, a + b):
            edges += [(n, i), (n, j)]
            own[n] = [(n, i), (n, j)]
            relays.append(n)
            n += 1
    return n, edges, own, relays


def deviation_slacks(n, edges, own, w, alpha):
    """Exact minimum slack per deviation family (slack >= 0 <=> the move does not strictly improve).
    DEL: sell one owned edge; SWP: re-point one owned edge; BUY: add one edge; REL: sell two owned
    edges and buy one (relocation, net one purchase saved)."""
    adj = adj_of(range(n), edges)
    dist = [bfs(adj, v) for v in range(n)]
    eset = {frozenset(e) for e in edges}

    def dcost(v, new_edges):
        d2 = bfs(adj_of(range(n), new_edges), v)
        if len(d2) < n:
            return None
        return sum(w[z] * (d2[z] - dist[v][z]) for z in range(n))

    best = {'DEL': None, 'SWP': None, 'BUY': None, 'REL': None}

    def note(fam, s):
        if s is not None and (best[fam] is None or s < best[fam]):
            best[fam] = s
    for v in range(n):
        mine = own.get(v, [])
        for e in mine:
            rest = [f for f in edges if f != e]
            c = dcost(v, rest)
            note('DEL', None if c is None else c - alpha)
            other = e[1] if e[0] == v else e[0]
            for t in range(n):
                if t != v and t != other and frozenset((v, t)) not in eset:
                    c = dcost(v, rest + [(v, t)])
                    note('SWP', None if c is None else c)
        for i in range(len(mine)):
            for j in range(i + 1, len(mine)):
                rest = [f for f in edges if f != mine[i] and f != mine[j]]
                rset = {frozenset(f) for f in rest}
                for t in range(n):
                    if t != v and frozenset((v, t)) not in rset:
                        c = dcost(v, rest + [(v, t)])
                        note('REL', None if c is None else c - alpha)
        for t in range(n):
            if t != v and frozenset((v, t)) not in eset:
                note('BUY', alpha + dcost(v, edges + [(v, t)]))
    return best


def section_K():
    print("Section K: S(K_{2,3}) / S(K_{3,3}) single-edge tightness barrier")
    # S(K_{3,3}), hub weight 1, relay weight 0 (paper_repo_draft/.../OVERVIEW.md l.18-19)
    n, edges, own, relays = subdivided_kab(3, 3)
    w = [Fr(1)] * 6 + [Fr(0)] * 9
    W = sum(w)
    sW = deviation_slacks(n, edges, own, w, W)
    sH = deviation_slacks(n, edges, own, w, W * Fr(1, 2))
    sE = deviation_slacks(n, edges, own, w, W + Fr(1, 100))
    w1 = [Fr(1)] * 6 + [Fr(1)] * 9
    sR = deviation_slacks(n, edges, own, w1, sum(w1))
    check('K', 'S(K33) w_relay=0, alpha=W: DEL/SWP/BUY/REL all non-improving, REL exactly tight',
          min(sW.values()) >= 0 and sW['REL'] == 0, str(sW))
    check('K', 'S(K33) w_relay=0, alpha=W/2: still a Nash point of these families (BUY tight)',
          min(sH.values()) >= 0 and sH['BUY'] == 0, str(sH))
    check('K', 'S(K33) alpha=W+1/100: relocation gains exactly 1/100  [expected failure]', sE['REL'] == -Fr(1, 100))
    check('K', 'S(K33) relay weight 1, alpha=W: some relocation strictly improves  [expected failure]', sR['REL'] < 0)
    thr33 = Fr(sW['DEL'] + W, W)                                # largest alpha/W with DEL slack >= 0
    check('K', 'S(K33): single-edge (DEL/SWP/BUY) stability holds up to alpha/W = 5/3 exactly',
          thr33 == Fr(5, 3) and sW['SWP'] >= 0 and sW['BUY'] >= 0, str(thr33))
    # S(K_{2,3}) = Theta(4,4,4): hub weight 1, centre weight 2, relay weight 0
    n2, e2, o2, r2 = subdivided_kab(2, 3)
    w2 = [Fr(1)] * 2 + [Fr(2)] * 3 + [Fr(0)] * 6
    W2 = sum(w2)
    s2 = deviation_slacks(n2, e2, o2, w2, W2)
    thr23 = Fr(s2['DEL'] + W2, W2)
    check('K', 'S(K23)=Theta(4,4,4) (1,2,0): single-edge stability up to alpha/W = 7/4 exactly, '
          'relocation already improving at alpha = W', thr23 == Fr(7, 4) and s2['SWP'] >= 0 and s2['BUY'] >= 0
          and s2['REL'] < 0, str((thr23, s2)))
    # P9-5 regime (alpha = 4W/3): with a small positive relay weight S(K33) survives every single-edge
    # move, so a real-weight exclusion at 4W/3 must use a two-edge move: relocation (checked here) or the
    # price-neutral 'clone' 2-swap (sell both, rebuy parallel to a disjoint relay; gains 2 x relay weight,
    # not enumerated here). The P9-5 cycle certificates use two-edge rows. With unit weights DEL already fails.
    wt = [Fr(1)] * 6 + [Fr(1, 1000)] * 9
    st = deviation_slacks(n, edges, own, wt, Fr(4, 3) * sum(wt))
    su = deviation_slacks(n, edges, own, w1, Fr(4, 3) * sum(w1))
    check('K', 'S(K33) relay weight 1/1000, alpha=4W/3: DEL/SWP/BUY slacks > 0 but relocation improves',
          st['DEL'] == Fr(499, 250) and st['SWP'] == Fr(499, 500) and st['BUY'] > 0 and st['REL'] == -Fr(201, 100),
          str(st))
    check('K', 'S(K33) unit weights, alpha=4W/3: single-edge DEL/SWP already improve (ordinary game)',
          su['DEL'] == -2 and su['SWP'] == -1, str(su))
    # PBC-3D needs alpha > W or mu(u) > 0: S(K33) at alpha = W, w_relay = 0 is relocation-stable, yet
    # its conclusion P <= (N+1)/2 fails (P = 9 > 8) and a child endpoint has three BFS parents.
    adj = adj_of(range(n), edges)
    theta = [sum(w[z] * d for z, d in bfs(adj, v).items()) for v in range(n)]
    q = min(range(n), key=lambda v: theta[v])
    dq = bfs(adj, q)
    multi = [v for v in range(6) if sum(1 for x in adj[v] if dq[x] == dq[v] - 1) >= 2]
    check('K', 'S(K33) (alpha=W, w_relay=0) violates the PBC-3D conclusion: P=9 > (N+1)/2=8, multi-parent ends',
          len(relays) * 2 > n + 1 and len(multi) > 0)
    print("  S(K33): alpha=W slacks %s; single-edge window up to alpha/W=%s; S(K23)(1,2,0) window up to %s" %
          ({k: str(v) for k, v in sW.items()}, thr33, thr23))


# =====================================================================================
def main():
    print("=" * 96)
    print("verify_audit.py -- independent hostile audit of Theorem UFin-Unrestricted (Wave 39)")
    print("=" * 96)
    caps = section_A()
    section_B()
    section_C()
    section_D()
    section_E()
    section_F()
    section_G(caps)
    section_H()
    section_I()
    section_J()
    section_K()
    n_ok = sum(1 for r in RESULTS if r[2])
    n_all = len(RESULTS)
    print("=" * 96)
    print("EXECUTIVE SUMMARY")
    print("-" * 96)
    print("  checks passed: %d / %d" % (n_ok, n_all))
    print("  (a) Theorem UFin-Unrestricted (W < alpha <= 2W, all Delta(H), all real w > 0):")
    print("      CONDITIONAL GO. All eight 1-bit certificates, the 24-row certificate, every cap,")
    print("      Stage-A/Stage-B coefficient, the Step-4 polynomial, the J = 21 crossover, D <= 78*3^20")
    print("      and N < 2^339 re-derive exactly. No proof-breaking (CRITICAL) defect found.")
    print("  MAJOR  M1: Wave 39 (M0) (report l.100-101) is false as printed: the R_>=4^(0) coefficient")
    print("             must be deg_H (as in Wave 36 Lemma 2.1, which is exact), not deg_H + 2. K5")
    print("             counterexample above; violated on random graphs too. Carried into Stage-A1,")
    print("             LHS_A and verifier r1 'O0_cnt' = 6 (should be 4). Fix: LHS_A coefficient becomes")
    print("             3deg/4 >= 3, Q_B needs only deg, M = 24 still absorbs; every constant unchanged.")
    print("  MAJOR  M2: N <= 31,280 D^4 + 45P (codex s.9, arbitrary degree; load-bearing) exists only")
    print("             as a sketch ('the head-gap argument ... otherwise applies unchanged'). This audit")
    print("             reconstructed each modification and found no error; it must be written out.")
    print("  MINOR: m-P <= 139D^2+15D^3 sqrtN is mis-cited to codex s.9 (true source: gap_constants.md")
    print("         l.34 / bstar_counts.md l.26-30; re-derived here as 12D^3 sqrtN + 132D^2);")
    print("         gap_constants.md is titled 'unit-weight' and borrows gap_shallow notation (lines 7-13")
    print("         use only Wave 30 eta_u and mu, so they are weight-general); report l.168 says alpha > 2W")
    print("         'immediately closes' (unsupported for real weights; the theorem itself is correctly")
    print("         scoped to W < alpha <= 2W, the polynomial alone holds for all alpha > W); k(w) vs k_w")
    print("         notation clash; report runtime ~9.5 s vs replayed 14.5 s wall.")
    print("  INFO : T4 has 8/29 non-tight multipliers (valid, merely not minimal); Stage-B M = 20")
    print("         would already suffice with the exact d + 1 need (report uses d + 2, so M = 24).")
    print("  BARRIER: S(K33) (relay weight 0) is single-edge stable up to alpha = 5W/3 and S(K23)(1,2,0)")
    print("         up to 7W/4, so single-edge moves cannot close Problem 9; at alpha = W, w_relay = 0")
    print("         S(K33) is relocation-tight and violates the PBC-3D conclusion. The Tier-1 chain uses")
    print("         relocation (PBC-1/3D) and needs alpha > W or w > 0 exactly where the barrier says.")
    print("  (b) Theorem P9-5 (alpha >= 4n/3 => tree): CONDITIONAL GO. Mathematics holds; scope real w > 0,")
    print("      alpha >= 4W/3, alpha <= 2W row never used (nmax = 0 in all 1,368 cycle certs). Blocked by")
    print("      packaging: unbundled/unrefereed framework papers, unhashed trust-path inputs, '100% CERTIFIED'.")
    print("  (c) Tier-2 closures: G4-SubW, BIP-G4, ET-Bip-Cubic-intPM, VT-Cubic-intPM-D<=5 GO; VT-G4,")
    print("      G4-Girth2Dm1-All, 4Ear-Univ(1) CONDITIONAL GO; 4Ear corollary CONDITIONAL GO for alpha > W only;")
    print("      W12-2 NO-GO as written (CRITICAL: W12-1b uses d+(q) = deg_H(q), the retracted W3S-2c).")
    print("      (b)/(c) verdicts come from the sub-audits in tier2/ plus spot checks in FULL_PROOF_AUDIT.md;")
    print("      only Section K above is machine-checked here.")
    print("=" * 96)
    if n_ok != n_all:
        print("AUDIT VERIFIER: %d CHECK(S) FAILED" % (n_all - n_ok))
        sys.exit(1)
    print("AUDIT VERIFIER: ALL %d CHECKS PASSED (exit 0)" % n_all)


if __name__ == "__main__":
    main()
