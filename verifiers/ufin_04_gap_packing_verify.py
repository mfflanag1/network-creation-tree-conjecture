"""Single-purchase distance sums and the integer packing cutoff, using in-memory graphs."""
from collections import deque
from fractions import Fraction


def distances(graph, start, extra=None):
    dist = [-1] * len(graph)
    dist[start] = 0
    queue = deque([start])
    while queue:
        u = queue.popleft()
        neighbors = graph[u]
        if extra is not None and u in extra:
            neighbors = neighbors | set(extra)
        for v in neighbors:
            if dist[v] < 0:
                dist[v] = dist[u] + 1
                queue.append(v)
    assert min(dist) == 0
    return dist


def build(n, edges):
    graph = [set() for _ in range(n)]
    for u, v in edges:
        graph[u].add(v)
        graph[v].add(u)
    return graph


def fixtures():
    for n in (9, 14, 19):
        yield build(n, [(i, i + 1) for i in range(n - 1)])
        yield build(n, [(i, (i + 1) % n) for i in range(n)])
    yield build(25, [(i, i + 1) for i in range(25) if i % 5 < 4]
                + [(i, i + 5) for i in range(20)])
    yield build(18, [(i, (i + 1) % 18) for i in range(18)] + [(1, 9), (4, 12)])
    yield build(31, [(i, (i - 1) // 2) for i in range(1, 31)])


def check_metric(graph, controls):
    n = len(graph)
    ds = [distances(graph, u) for u in range(n)]
    diam = max(map(max, ds))
    balls = [min(sum(d <= j for d in row) for row in ds) for j in range(diam + 1)]
    weights = [[1] * n, [1 + i % 5 for i in range(n)], [n*n] + [1] * (n - 1)]
    rows = 0
    for u, row in enumerate(ds):
        gains = []
        for x in range(n):
            new_row = distances(graph, u, (u, x))
            gains.append([d - new for d, new in zip(row, new_row)])
            assert gains[-1] == [max(0, d - ds[x][z] - 1) for z, d in enumerate(row)]
        prices = []
        for ws in weights:
            prices.append(max(Fraction(sum(g * w for g, w in zip(candidate, ws)), sum(ws))
                              for candidate in gains))
        for radius in range(2, diam + 1):
            for k in range(radius - 1):
                area = (radius - k - 1) * balls[k] + sum(balls[:k])
                dest = [x for x in range(n) if row[x] <= radius + k]
                target_sums = [sum(gains[x][z] for x in dest) for z in range(n)]
                for z in range(n):
                    if row[z] >= radius:
                        assert target_sums[z] >= area
                        rows += 1
                        # A detour can use the furthest layer about the chosen path point.
                        for y in range(n):
                            if row[y] == radius and row[y] + ds[y][z] == row[z]:
                                if any(ds[y][x] <= k and row[x] > radius + k - 1
                                       for x in range(n)):
                                    controls.add("destination containment")
                        if target_sums[z] < area + balls[k]:
                            controls.add("free traversal")
                    if row[z] == radius - 1 and target_sums[z] < area:
                        controls.add("closer target")
                for ws, price in zip(weights, prices):
                    outer = sum(ws[z] for z in range(n) if row[z] >= radius)
                    assert price * len(dest) * sum(ws) >= area * outer
    for ws in weights:
        den = sum(ws)
        price = max(Fraction(sum(ws[z] * max(0, ds[u][z] - ds[x][z] - 1) for z in range(n)), den)
                    for u in range(n) for x in range(n))
        theta = [Fraction(sum(w*d for w, d in zip(ws, row)), den) for row in ds]
        median = min(theta)
        for centers in (set(), {z for z, w in enumerate(ws) if w > 1}):
            leaf_price = max((Fraction(sum(ws[z] * max(0, ds[s][z] - ds[x][z])
                                           for z in range(n)), den)
                              for s in centers for x in range(n)), default=Fraction(0))
            both = max(price, leaf_price)
            star_mass = Fraction(sum(ws[s] for s in centers), den)
            for x, row in enumerate(ds):
                shell = sum(w*abs(d-median) for w, d in zip(ws, row)) / den
                assert shell <= 4*(both+1-star_mass) + 3*(theta[x]-median)
            assert diam <= 2*(median+both+1)
        for row in ds:
            for radius in range(1, diam + 1):
                if 2 * sum(w for w, d in zip(ws, row) if d < radius) > den:
                    assert diam <= 4 * radius - 2 + 4 * price
    return rows


def check_integer_steps():
    rad = 8
    lower = 1
    for j in range(40):
        assert rad == (17 * 3**j - 1) // 2
        assert lower >= 2**j * 3**(j * (j-1) // 2)
        assert 8 * rad + 10 <= 78 * 3**j
        lower *= Fraction(rad, 4)
        rad = 3 * rad + 1
    C, s, J = 10**48, 6, 23
    def growth(j):
        return Fraction(2**j * 3**(j*(j-1)//2), C*(78*3**j)**s)
    assert growth(J) > 1 >= growth(J-1)
    assert growth(J+1) / growth(J) == 2*3**(J-s)
    cutoff = C*(78*3**(J-1))**s
    assert 2**406 < cutoff < 2**407
    return J, cutoff.bit_length()


def main():
    controls = set()
    rows = sum(check_metric(graph, controls) for graph in fixtures())
    assert controls == {"destination containment", "closer target", "free traversal"}
    j, bits = check_integer_steps()
    print("PASS 9 graphs, exact inserted-link BFS, 3 weight vectors, majority balls and common distance shells")
    print("PASS far-target and destination-sum checks:", rows)
    print("PASS 3 metric negative controls and predecessor rejection at J-1")
    print("PASS integer packing: J =", j, "with C = 10^48, s = 6; strict power-of-two cutoff exponent", bits)


if __name__ == "__main__":
    main()
