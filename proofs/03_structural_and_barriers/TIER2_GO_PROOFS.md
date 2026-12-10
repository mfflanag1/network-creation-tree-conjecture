# Complete Written Proofs of the Four Audit-GO Structural Closures

This document provides self-contained proofs for all four Tier-2 structural theorems that received an unconditional **GO** in the independent hostile audit (`verifiers/struct_01_g4_subw_bip_verify.py` and `verifiers/struct_02_cubic_bi_vt_verify.py`), matching Appendix B of `paper/main.tex`.

Every theorem below applies to any finite simple $2$-connected equilibrium block $H = (V, E)$ of order $N = |V|$ with **arbitrary positive real vertex weights** $w : V \to \mathbb{R}_{>0}$ ($W := \sum_{z \in V} w(z)$, preserving arbitrary attached trees and center-paid one-hop stars) and **arbitrary edge ownership** $O$.

---

## 1. Preliminaries: `G4-Dist` and `G4-Pair-Master`

For any vertex $u \in V$, let $\mathcal{D}_u$ be the BFS shortest-path DAG rooted at $u$, $\operatorname{par}_u(v) := \{x \in N_H(v) : d_H(u, x) = d_H(u, v) - 1\}$, and $\operatorname{uch}_u(v) := \{x \in N_H(v) : d_H(u, x) = d_H(u, v) + 1,\; \operatorname{par}_u(x) = \{v\}\}$. Let $O^+(v)$ be the edges owned by $v$ ($k_v := |O^+(v)|$), and define:
$$E_{\mathrm{non}}^*(v, u) := \{vx \in E(H) : x \notin \operatorname{uch}_u(v)\}, \qquad E_{\mathrm{non}}(v, u) := O^+(v) \cap E_{\mathrm{non}}^*(v, u).$$
Let $F_u^{\mathrm{uniq}} := \{pw \in E(H - u) : \operatorname{par}_u(w) = \{p\}\}$, $M_{\ge 2}(u) := \{w \in V \setminus \{u\} : |\operatorname{par}_u(w)| \ge 2\}$, and define the free-edge graph $H_{\mathrm{free}}(u) := (V \setminus \{u\}, E(H - u) \setminus F_u^{\mathrm{uniq}})$.

### Lemma 1.1 (`G4-Dist` — Distance Preservation)
*Fix distinct $u, v \in V$. Form $H_v$ by deleting $E_{\mathrm{non}}(v, u) \setminus \{vu\}$ and ensuring $uv \in E(H_v)$ (buying $uv$ if $uv \notin E(H)$; retaining $uv$ if $uv \in E(H)$), keeping all pendant star edges intact. Then $d_{H_v}(u, z) \le d_H(u, z)$ for every $z \in V$, and $v$'s total distance change obeys*
$$\Delta\operatorname{dist}(v) \;\le\; W + W\bigl(\theta(u) - \theta(v)\bigr) - \bigl(1 + d_H(u, v)\bigr) w(v).$$
*In particular, at a weighted transmission median $q \in \arg\min_V \theta$ and $\alpha \ge W/t$ ($t \in \mathbb{Z}_{\ge 1}$), every $v \in V \setminus \{q\}$ satisfies $|E_{\mathrm{non}}(v, q) \setminus \{vq\}| \le t - \mathbf{1}_{v \in N_H(q)}$.*

**Proof.** Fix any $z \in V$ and a shortest $u\text{--}z$ path $P = (u = x_0, x_1, \dots, x_r = z)$ in $H$. If $P$ uses any deleted edge (all incident to $v$), then $v = x_i$ for a unique $1 \le i \le r$.
- If $i = r$ ($z = v$), $uv \in E(H_v)$ gives $d_{H_v}(u, v) = 1 \le r$.
- If $i < r$ and $v x_{i+1} \in E(H_v)$, the walk $u \to v \to x_{i+1} \to \dots \to z$ has length $1 + (r - i) \le r$.
- If $i < r$ and $v x_{i+1} \notin E(H_v)$, then $x_{i+1} \notin \operatorname{uch}_u(v)$, so $x_{i+1}$ has another parent $v' \neq v$ at depth $i$ whose shortest $u\text{--}v'$ path $Q$ stays at depths $< i$ internally (hence avoids $v$ and survives in $H_v$), giving a $u\text{--}z$ walk $Q + (v' x_{i+1}) + (x_{i+1} \dots z)$ in $H_v$ of length $r$.

Hence $d_{H_v}(v, z) \le 1 + d_{H_v}(u, z) \le 1 + d_H(u, z)$ for every $z \neq v$ (and identically for any center-paid star leaf $\ell_z$ of $z \neq v$, adding $+1$ to both sides). On $v$'s own fiber, $d_{H_v}(v, v) = 0 = (1 + d_H(u, v)) - (1 + d_H(u, v))$ and every retained leaf $\ell_v$ of $v$ has $d_{H_v}(v, \ell_v) = 1 = (1 + d_H(u, \ell_v)) - (1 + d_H(u, v))$. Summing $w(z)(d_{H_v}(v, z) - d_H(v, z))$ yields the inequality. When $\theta(q) \le \theta(v)$ and $|E_{\mathrm{non}}(v, q) \setminus \{vq\}| \ge t + 1 - \mathbf{1}_{v \in N_H(q)}$, the edge-fee saving is $\ge t\alpha \ge W > W - (1 + d_H(q, v))w(v) \ge \Delta\operatorname{dist}(v)$, contradiction. $\square$

### Lemma 1.2 (`G4-Pair-Master` — Order-Free Two-Sided Obstruction)
*At $\alpha \ge W$ (arbitrary degrees, arbitrary ownership, arbitrary real $w > 0$), for every pair of distinct $u, v \in V$ (with **no** assumption on $\theta(u)$ vs $\theta(v)$):*
$$|E_{\mathrm{non}}(v, u)| + |E_{\mathrm{non}}(u, v)| \;\le\; \begin{cases} 3 & \text{if } uv \notin E(H), \\ 2 & \text{if } uv \in E(H). \end{cases}$$

**Proof.** Put $a := |E_{\mathrm{non}}(v, u)|$ and $b := |E_{\mathrm{non}}(u, v)|$.
- **Non-edge ($uv \notin E(H)$):** Player $v$ deletes $E_{\mathrm{non}}(v, u)$ and buys $vu$ (net cost $(1 - a)\alpha$); player $u$ deletes $E_{\mathrm{non}}(u, v)$ and buys $uv$ (net cost $(1 - b)\alpha$). Applying Lemma 1.1 to both deviations and adding cancels $W(\theta(u) - \theta(v))$ identically:
  $$(a + b - 2)\alpha \;\le\; 2W - \bigl(1 + d_H(u, v)\bigr)\bigl(w(u) + w(v)\bigr) \;<\; 2W.$$
  Because $\alpha \ge W$ and $w(u) + w(v) > 0$ (strictly essential — see the $S(K_{3,3})$ zero-relay-weight boundary!), $a + b - 2 < 2 \implies a + b \le 3$.
- **Edge ($uv \in E(H)$, WLOG $v \to u \in O^+(v)$):** Here $vu \in E_{\mathrm{non}}(v, u)$ ($a \ge 1$). Player $v$ retains $vu$ and deletes $E_{\mathrm{non}}(v, u) \setminus \{vu\}$ (saving $(a - 1)\alpha$), while player $u$ deletes $E_{\mathrm{non}}(u, v)$ and buys $0$ edges (saving $b\alpha$). Summing Lemma 1.1 yields $(a + b - 1)\alpha \le 2W - 2(w(u) + w(v)) < 2W$, forcing $a + b \le 2$. $\square$

---

## 2. Theorem `G4-SubW` (Average Degree $\bar{d}(H) \ge 2t + 2$ Excluded at $\alpha \ge W / t$)

**Statement.** *For any integer $t \ge 1$ and $\alpha \ge W / t$ (arbitrary real $w > 0$, all girths $g \ge 3$), every $2$-connected equilibrium block $H$ satisfies*
$$|E(H)| + |M_{\ge 2}(q)| + \deg_H(q) \;\le\; (t + 1)(N - 1),$$
*so $\bar{d}(H) < 2t + 2$. In particular, at $t = 1$ ($\alpha \ge W$), no block has $\bar{d}(H) \ge 4$ (a direct corollary of $|E(H)| \le 2N - 2$).*

**Proof.** Every edge of $H_{\mathrm{free}}(q)$ has its owner in $V \setminus \{q\}$, and by Lemma 1.1 every $v \in V \setminus \{q\}$ has outdegree at most $t - \mathbf{1}_{v \in N_H(q)}$ in $H_{\mathrm{free}}(q)$. Because every vertex $w \in V \setminus (\{q\} \cup N_H(q))$ with $|\operatorname{par}_q(w)| = 1$ contributes one edge to $F_q^{\mathrm{uniq}}$ while $q$ has $\deg_H(q)$ incident edges outside $H - q$, we have $|E(H_{\mathrm{free}}(q))| = |E(H)| - \deg_H(q) - (N - 1 - \deg_H(q) - |M_{\ge 2}(q)|) = |E(H)| - N + 1 + |M_{\ge 2}(q)|$. Summing outdegrees in $H_{\mathrm{free}}(q)$ over $V \setminus \{q\}$ gives
$$|E(H)| - N + 1 + |M_{\ge 2}(q)| \;\le\; t(N - 1) - \deg_H(q) \;\implies\; |E(H)| + |M_{\ge 2}(q)| + \deg_H(q) \;\le\; (t + 1)(N - 1) < (t + 1)N,$$
so $\bar{d}(H) = 2|E(H)| / N < 2t + 2$. $\square$

---

## 3. Theorem `BIP-G4` (All Bipartite Blocks with $\delta(H) \ge 3$ Excluded at $\alpha \ge W$)

**Statement.** *For any integer $t \ge 1$ and $\alpha \ge W / t$ (arbitrary real $w > 0$, all girths $g \ge 4$), no finite connected bipartite $2$-connected block $H$ has minimum degree $\delta(H) \ge 2t + 1$. In particular, at $t = 1$ ($\alpha \ge W$), no bipartite block has $\delta(H) \ge 3$.*

**Proof.** Fix a weighted median $q \in V(H)$ and let $L_k := \{v \in V : d_H(q, v) = k\}$ ($0 \le k \le e := \operatorname{ecc}_H(q) \ge 2$). By Lemma 1.1, $H_{\mathrm{free}}(q)$ admits an orientation $\vec{O}_{\mathrm{free}}$ in which every $v \in V \setminus \{q\}$ has outdegree $\le t$. Because $H$ is bipartite, every edge joins $L_k$ to $L_{k+1}$ for some $0 \le k < e$. Partition the edges between $L_k$ and $L_{k+1}$ into:
- $U_k$: unique-parent edges (plus all $\deg_H(q)$ edges at $k = 0$),
- $D_k$: free edges oriented downward ($L_k \to L_{k+1}$) in $\vec{O}_{\mathrm{free}}$,
- $W_k$: free edges oriented upward ($L_{k+1} \to L_k$) in $\vec{O}_{\mathrm{free}}$.

Put $U_e = D_e = W_e := 0$ and define the layer potential
$$\Psi_k^{(t)} \;:=\; (t + 1)(U_k + W_k) - t D_k \qquad (0 \le k \le e).$$
At any $v \in L_k$ ($1 \le k \le e$) of degree $d := \deg_H(v) \ge 2t + 1$ with $p := |\operatorname{par}_q(v)| \ge 1$, let $(u_{\mathrm{in}}, d_{\mathrm{in}}, w_{\mathrm{out}})$ count its incident `(U, D, W)` edges to $L_{k-1}$ (sum $p$, $u_{\mathrm{in}} = \mathbf{1}_{p = 1}$) and $(u_{\mathrm{out}}, d_{\mathrm{out}}, w_{\mathrm{in}})$ count its incident `(U, D, W)` edges to $L_{k+1}$ (sum $d - p$). Then $w_{\mathrm{out}} + d_{\mathrm{out}} \le t$, $\Psi_{\mathrm{in}}^{(t)}(v) = (2t + 1)(u_{\mathrm{in}} + w_{\mathrm{out}}) - t p$, and $\Psi_{\mathrm{out}}^{(t)}(v) = (t + 1)(d - p) - (2t + 1) d_{\mathrm{out}}$, yielding
$$(t + 1)\Psi_{\mathrm{out}}^{(t)}(v) - t\Psi_{\mathrm{in}}^{(t)}(v) \;=\; (t + 1)^2 d - (2t + 1)p - t(2t + 1)(u_{\mathrm{in}} + w_{\mathrm{out}}) - (t + 1)(2t + 1)d_{\mathrm{out}}.$$
- If $p = 1$: $u_{\mathrm{in}} = 1, w_{\mathrm{out}} = 0, d_{\mathrm{out}} \le t$, giving $\ge (t + 1)^2 d - (t + 1)^2(2t + 1) = (t + 1)^2(d - 2t - 1) \ge 0$.
- If $p \ge 2$: $u_{\mathrm{in}} = 0$, $p + d_{\mathrm{out}} \le d$, and $w_{\mathrm{out}} + d_{\mathrm{out}} \le t$, so rewriting as $(t + 1)^2 d - (2t + 1)(p + d_{\mathrm{out}}) - t(2t + 1)(w_{\mathrm{out}} + d_{\mathrm{out}})$ gives $\ge t^2(d - 2t - 1) \ge 0$.

Summing over $v \in L_k$ gives $(t + 1)\Psi_k^{(t)} \ge t\Psi_{k-1}^{(t)}$ for all $1 \le k \le e$. Since $\Psi_0^{(t)} = (t + 1)\deg_H(q) > 0$, induction gives $0 = \Psi_e^{(t)} \ge \bigl(\frac{t}{t+1}\bigr)^e \Psi_0^{(t)} > 0$, contradiction. $\square$

---

## 4. Theorem `ET-Bip-Cubic-intPM` (All Bi-Transitive Bipartite Cubic Blocks)

For any graph $H$, define the root-free mutual-non-child graph $S_{\ge 2}(H)$ on $V(H)$ with edge $\{u, v\} \in E(S_{\ge 2}(H))$ iff $u \neq v$ and $\operatorname{uch}_u(v) = \operatorname{uch}_v(u) = \emptyset$. By Lemma 1.2 (`G4-Pair-Master`), every edge $\{u, v\} \in E(S_{\ge 2}(H))$ enforces $k_u + k_v \le 3$ (and $\le 2$ if $uv \in E(H)$).

**Statement.** *Let $H = (X \sqcup Y, E)$ be any finite connected $2$-connected bi-transitive (including all vertex-transitive and all semi-symmetric/edge-transitive) bipartite cubic graph. At $\alpha \ge W$ (arbitrary real $w > 0$), root-free integer `G4-Pair-Master` is infeasible on $H$; hence $H$ admits no pure Nash equilibrium.*

**Proof.** Since $H$ is bipartite cubic, $|X| = |Y| = N/2$. Bi-transitivity gives constant eccentricities $e_X$ on $X$ and $e_Y$ on $Y$; put $D := \max(e_X, e_Y) \ge 2$, WLOG $e_X = D$, so connectivity gives $e_Y \in \{D - 1, D\}$.
1. **Non-bipartiteness of $S_{\ge 2}(H)$ (`BiEcc-Bip-OddS2`):** For any $u, w \in V(H)$ with $d_H(u, w) \in \{e_u - 1, e_u\}$, we have $\operatorname{uch}_u(w) = \emptyset$: if $d_H(u, w) = e_u$ then $w$ has no children; if $d_H(u, w) = e_u - 1$ then any child $z \in N_H(w) \cap L_{e_u}(u)$ has no neighbor at depth $e_u + 1$ and (by bipartiteness) none in $L_{e_u}(u)$, so all $\deg_H(z) = 3 \ge 2$ neighbors of $z$ lie in $L_{e_u - 1}(u)$, hence $z \notin \operatorname{uch}_u(w)$. Take any $xy \in E(H)$ ($x \in X, y \in Y$) and $z \in L_D(x)$ ($e_z = D$): by bipartiteness $d_H(y, z) = D - 1 \in \{e_Y - 1, e_Y\}$ and $d_H(z, y) = D - 1 = e_z - 1$, so both $\{x, z\}$ and $\{y, z\}$ lie in $E(S_{\ge 2}(H))$. Any proper $2$-coloring $c$ of $S_{\ge 2}(H)$ must satisfy $c(x) \neq c(z)$ and $c(y) \neq c(z)$, forcing $c(x) = c(y)$ across every edge of $H$, contradicting connectivity of $H$. Moreover, checking odd $D$ ($z \in Y, y \in N(x), x' \in N(z)$) and even $D$ ($z \in X, y \in N(x)$, plus $y' \in L_D(y)$ or $y' \in N(w)$ for $w \in L_{D-1}(y)$) confirms $E_X := E(S_{\ge 2}[X])$, $E_Y := E(S_{\ge 2}[Y])$, and $E_{XY} := E(S_{\ge 2}) \cap (X \times Y)$ are all non-empty.
2. **Regularity averaging contradiction:** By bi-transitivity, $E_X$, $E_Y$, and $E_{XY}$ are regular of positive degrees $d_X, d_Y, d_{XY} \ge 1$. Summing $k_u + k_v \le 3$ over $E_X$ and $E_Y$ gives $\sum_{x \in X} k_x \le \frac{3}{2}|X|$ and $\sum_{y \in Y} k_y \le \frac{3}{2}|Y|$; their sum equals $|E(H)| = \frac{3}{2} N$, forcing equality $k_u + k_v = 3$ on every edge of $E_X$ and $E_Y$. Likewise summing over $E_{XY}$ forces $k_x + k_y = 3$ on every edge of $E_{XY}$. Because $k_v \in \mathbb{Z}$, the partition $\{v : k_v \ge 2\} \sqcup \{v : k_v \le 1\}$ properly $2$-colors $S_{\ge 2}(H)$, contradicting Step 1. $\square$

---

## 5. Theorem `VT-Cubic-intPM-D<=5` (All Vertex-Transitive Cubic Blocks of Diameter $D \le 5$)

**Statement.** *Let $H$ be any finite connected $2$-connected vertex-transitive cubic graph of diameter $D \le 5$ (bipartite or non-bipartite; note by the cubic Moore bound this is a finite family with $N \le 94$). At $\alpha \ge W$ (arbitrary real $w > 0$), root-free integer `G4-Pair-Master` is infeasible on $H$; hence $H$ admits no pure Nash equilibrium.*

*(Note: `verifiers/struct_02_cubic_bi_vt_verify.py` verifies benchmark galleries, expanded one-hop stars, and negative controls; the universal statement for all $D \le 5$ rests on the hand proof below.)*

**Proof.** If $D = 1$, $H = K_4$ ($S_{\ge 2}(K_4) = K_4$, non-bipartite). Assume $D \ge 2$. If $S_{\ge 2}(H)$ is non-bipartite, vertex-transitivity makes $S_{\ge 2}(H)$ regular of degree $d_S \ge 1$, so summing $k_u + k_v \le 3$ over $E(S_{\ge 2}(H))$ against $\sum_v k_v = \frac{3}{2} N$ forces $k_u + k_v = 3$ on every edge of $S_{\ge 2}(H)$, giving the proper $2$-coloring $\{k_v \ge 2\} \sqcup \{k_v \le 1\}$, contradiction.

Assume therefore that $S_{\ge 2}(H)$ is **bipartite**. By Section 4, $H$ is non-bipartite. Set $S_D(u) := \{z \in L_D(u) : |N_H(z) \cap L_{D-1}(u)| = 1\}$.
- **$S_D(u) \neq \emptyset$:** Otherwise $L_{D-1}(z) \cup L_D(z) \subseteq N_{S_{\ge 2}}(z)$ for every $z$, so any edge $uu' \in E(H)$ and $z \in L_D(u)$ satisfy $\{u, z\}, \{u', z\} \in E(S_{\ge 2}(H))$, contradicting bipartiteness of $S_{\ge 2}(H)$ by connectivity of $H$.
- **Invariant matching $\mu$ and $L$-cycle $2$-factor:** In any component $K_0 \sqcup K_1$ of $S_{\ge 2}(H)$, any $u \in K_0$ has a $z \in L_D(u) \subseteq K_1$ with $u \in S_D(z)$; then $u$'s two neighbors in $L_D(z)$ both lie in $N_{S_{\ge 2}}(z) \subseteq K_0$. Since $K_0 \subsetneq V(H)$ is a block of imprimitivity of $\operatorname{Aut}(H)$ and $H$ is connected cubic, every vertex has exactly $2$ neighbors in its own block and $1$ edge $\mu(u)$ outside, yielding an $\operatorname{Aut}(H)$-invariant perfect matching $\mu$ and $L$-cycle $2$-factor $H - \mu$ ($L \ge 3$).
- **Three distance lemmas (`CompleteCycle-Reduction`):**
  1. *$d_H(\mu(u), z) = D - 1$ for all $z \in L_D(u)$:* If $d_H(\mu(u), z) = D$, then $\{\mu(u), z\} \in E(S_{\ge 2}(H))$ alongside $\{u, z\} \in E(S_{\ge 2}(H))$, placing $\mu(u) \in K_0$, impossible.
  2. *$d_H(\mu(u), \mu(z)) = D - 2$ for all $z \in S_D(u)$:* Both cycle-neighbors $z_1, z_2$ of $z$ lie in $L_D(u)$, so by (1), $z, z_1, z_2$ all lie at distance $D - 1$ from $\mu(u)$; hence $z$'s neighbor at distance $D - 2$ from $\mu(u)$ must be $\mu(z)$.
  3. *$L_D(u) = S_D(u)$ (union of complete $L$-cycles):* If $z \in L_D(u) \setminus S_D(u)$, set $v := \mu(z) \in L_{D-1}(u)$. Then $z \notin \operatorname{uch}_u(v)$ (since $z$ has a second parent in $L_{D-1}(u)$) and $v$'s two cycle-neighbors lie outside $K_1 \supseteq L_D(u)$, so $\operatorname{uch}_u(v) = \emptyset$. Because $v \notin K_1 \implies \{u, v\} \notin E(S_{\ge 2}(H))$, we need $\operatorname{uch}_v(u) \neq \emptyset$. Neither cycle-neighbor $u_i$ of $u$ can be in $\operatorname{uch}_v(u)$ (if $u_i \in L_D(v)$, (1) gives $d_H(v, \mu(u_i)) = D - 1$, giving $u_i$ two parents in $L_{D-1}(v)$), forcing $\operatorname{uch}_v(u) = \{\mu(u)\}$, i.e., $w := \mu(u) \in S_D(v)$. Applying (2) to $w \in S_D(v)$ yields $D - 2 = d_H(\mu(v), \mu(w)) = d_H(z, u) = D$, contradiction.

Pick an $L$-cycle $C_u$ ($u_0 \in C_u$) and a complete $L$-cycle $C_z \subseteq L_D(u_0)$, and set $a_0 := \mu(u_0)$ and $b_j := \mu(z_j)$ ($j \in \mathbb{Z}_L$). By (2)–(3), $d_H(a_0, b_j) = D - 2$ for all $j \in \mathbb{Z}_L$:
- **$D = 2$:** $d_H(a_0, b_0) = 0 \implies u_0 = z_0$, impossible.
- **$D = 3$:** $a_0$ is adjacent to $u_0$ and all $L \ge 3$ vertices $b_j$, contradicting $\deg_H(a_0) = 3$.
- **$D = 4$:** Shortest paths from $a_0$ to $b_j$ (length $2$) cannot start $a_0 u_0$ (as $d_H(u_0, b_j) = 3$) or end at $\mu(x_i)$ for $a_0$'s cycle-neighbors $x_1, x_2$ (else $z_j = x_i$ has $d_H(u_0, z_j) = 2 < 4$), leaving at most $2$ vertices to cover $L \ge 3$ distinct $b_j$, impossible.
- **$D = 5$:** Under integer `G4-Pair-Master`, regularity of $S_{\ge 2}(H)$ forces $k_u + k_v = 3$ on every edge of $S_{\ge 2}(H)$, giving proper $2$-coloring $V(H) = A \sqcup B$ with $A = \{k_v \ge 2\}, B = \{k_v \le 1\}$. Each $L$-cycle $C \subseteq B$ has $L$ internal edges and $\sum_{v \in C} k_v \le L$, forcing $k_v = 1$ on $B$, $k_u = 2$ on $A$, every $L$-cycle directed, and every $\mu$-edge oriented $A \to B$ (so $H / \mathcal{C}$ is bipartite). Thus $a_0 \in B$ reaches $b_j \in A$ via length-$3$ paths $a_0 \xrightarrow{\mathrm{cyc}} x_i \xrightarrow{\mu} y_i \xrightarrow{\mathrm{cyc}} b_j$ ($i \in \{1, 2\}$), so the $\le 4$ cycle-neighbors of $y_1, y_2$ cover all $L$ vertices $b_j$, forcing $L \in \{3, 4\}$ and putting two distinct $b_r, b_s$ as the cycle-neighbors of $y_1$ on $C_{y_1} \subseteq A$.
  - If $L = 3$: $b_r b_s \in E(C_{y_1})$ and $z_r z_s \in E(C_z)$ form a $4$-cycle $(b_r, b_s, z_s, z_r)$ alongside triangle $(y_1, b_r, b_s)$, so $\operatorname{uch}_{b_s}(b_r) = \operatorname{uch}_{b_r}(b_s) = \emptyset$, forcing $\{b_r, b_s\} \in E(S_{\ge 2}[A])$ and contradicting $k_{b_r} + k_{b_s} = 4 > 3$.
  - If $L = 4$: $b_r, b_s$ are opposite on $C_{y_1}$ ($d_H(b_r, b_s) = 2$), so both cycle-neighbors of $b_r$ lie at distance $1$ from $b_s$, while on $C_z$ either $z_r z_s \in E(C_z)$ ($d_H(b_s, z_r) \le 2$) or their common neighbor $z' \in C_z$ gives $z_r$ two parents $b_r, z'$ at distance $2$ from $b_s$. Again $\operatorname{uch}_{b_s}(b_r) = \operatorname{uch}_{b_r}(b_s) = \emptyset$, forcing $\{b_r, b_s\} \in E(S_{\ge 2}[A])$ and contradicting $k_{b_r} + k_{b_s} = 4 > 3$. $\square$
