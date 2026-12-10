# Audit-GO Structural Closures & Multi-Edge Sharpness Barriers

## 1. Audit-GO Structural Closures (Full Proofs in `TIER2_GO_PROOFS.md` & `paper/main.tex` Appendix B)

Only structural theorems receiving an **unconditional GO** in the hostile audit are bundled in this release. Complete self-contained written proofs (including `G4-Dist` and `G4-Pair-Master`) are provided in [`TIER2_GO_PROOFS.md`](TIER2_GO_PROOFS.md) and Appendix B of `paper/main.tex`. All hold for **arbitrary positive real vertex weights $w(z) > 0$** and **arbitrary edge ownership** at **all $\alpha \ge W$**:

| Module | Audited GO Theorems | Scope & Basis |
| :--- | :--- | :--- |
| `verifiers/struct_01_g4_subw_bip_verify.py` | **`G4-SubW`** (all blocks with average degree $\bar{d}(H) \ge 4$, a corollary of $|E| \le 2N - 2$; and $\bar{d} \ge 2t + 2$ at $\alpha \ge W/t$) & **`BIP-G4`** (all bipartite blocks with $\delta(H) \ge 3$) | All $\alpha \ge W$, all $w > 0$. Independently verified on `42,899` G4 deviation cases + all `2,614` labelled bipartite $\delta \ge 3$ graphs ($n \le 9$) + `400` random graphs ($n \le 60$). |
| `verifiers/struct_02_cubic_bi_vt_verify.py` | **`ET-Bip-Cubic-intPM`** (all bi-transitive bipartite cubic blocks) & **`VT-Cubic-intPM-D<=5`** (all vertex-transitive cubic blocks of $D \le 5$, a finite family $N \le 94$) | All $\alpha \ge W$, all $w > 0$. Hand proofs & `G4-Pair-Master` re-derived line by line (verifier checks benchmark galleries & negative controls); `w(u) + w(v) > 0` respects the $S(K_{p,q})$ barrier. |

*(Excluded from this release by audit discipline: `W12-2` was removed as **NO-GO** because its Step 1 invoked `W12-1b` / retracted `W3S-2c`; `VT-G4`, `G4-Girth2Dm1-All`, and `Theorem 4Ear-Univ` were held out as **CONDITIONAL GO** pending standalone remediation of minor verifier/scope items documented in `FULL_PROOF_AUDIT.md` §§5.2–5.3.)*

---

## 2. Exact Infinite-Family $S(K_{p,q})$ Theorem & Multi-Edge Sharpness Barriers (`verifiers/barrier_01_skpq_tightness_verify.py`)

1. **Standalone Hand Proof (`CE_ENCORE_REPORT.md` §3, verified across all unit weight vectors for $2 \le p \le q \le 6$):**
   - For **all $p, q \ge 2$**, **all $\alpha > 0$**, **all $w > 0$**, and **every orientation**, $S(K_{p,q})$ has **no Nash equilibrium** — using ONLY price-neutral deviations:
     - **Lemma RR** (patterns `P1`–`P4` via exact `H1` and `P2-swap`/`P3` pairs) forces every relay to own both incident edges (`RR`) for all $\max(p, q) \ge 3$ (and $C_8$ has no `SWP`-feasible orientation for $w > 0$).
     - Under `RR`, taking any two vertex-disjoint relays $u = r_{a'b'}$ and $v = r_{ab}$ ($a' \neq a, b' \neq b$), their price-neutral `Clone` 2-swaps satisfy $\Delta_{\mathrm{clone}}(u \to v) + \Delta_{\mathrm{clone}}(v \to u) = -2(\rho_u + \rho_v) < 0$.
2. **Exact Single-Edge Insufficiency Barrier (Infinite Family Above $\alpha > W$):**
   - Under `RR`, the exact closed-form single-edge (`SWP + DEL + BUY`) supremum $\alpha_1^*(p, q)/W$ exceeds $1$ for **every $p, q \ge 3$**:
     - $\frac{5}{3}$ for $(3,3)$, $\frac{3}{2}$ for $\min=4$ or $(3,4)$, $\frac{4}{3}$ for $(3, q \ge 5)$, and $\frac{pq - p - q - 8}{pq - 2p - 2q} > 1$ for all $p, q \ge 5$; plus $\frac{7}{4}$ for $S(K_{2,3}) = \theta(4,4,4)$ (which contains $4$-ears!).
   - Explicitly witnessed in exact `Fraction` arithmetic for all $3 \le p \le q \le 15$ (`91` pairs) plus $S(K_{2,3})$ at $1.7W$ in `barrier_01_skpq_tightness_verify.py`.
3. **Exact $\alpha = W$ Boundary Tightness (`S(K_{3,3})`):**
   - With $w_{\text{hub}} = 1, w_{\text{relay}} = 0$, $S(K_{3,3})$ is an exact full Nash equilibrium for all $\alpha \in [W/2, W]$ (exact slacks at $\alpha = W = 6$: `DEL = 4`, `SWP = 1`, `BUY = 3`, `REL = 0`). Raising $\alpha = W + \varepsilon$ yields exact relocation gain $-\varepsilon$; raising $w_{\text{relay}} = r > 0$ yields exact clone gain $-2r$ at every $\alpha$.
4. **Exhaustive & High-Girth Empirical Benchmarks (`claude_ce_hunt/`):**
   - **Exhaustive $n \le 22$:** `0` full-NE counterexamples across all **$102{,}039$** $2$-connected girth-$\ge 8$ graphs ($7{,}268$ for $n \le 20$ + $94{,}771$ for $n = 21\text{--}22$, exact).
   - **Mixed-degree $\Delta \in \{4, 5\}$ ($n = 21\text{--}50$):** `0 / 3,891` full-NE counterexamples (`3` swap-stable, all $S(K_{p,q})$).
   - **Refutation of `SWP-Diam4` $\to$ Conjecture `SWP-Girth` ($g \ge 2D - 2$):** `GH(2,2)` (Tutte 12-cage, 126v, girth 12, diam 6, weights `1` vs `16`; `a1 = 1.047 > 1`, killed for full NE at all $\alpha, w > 0$ in its natural orientation) and two `Tutte+2` graphs (32v, girth 8, diam 5, `a1 < 1`) are exact integer swap-stable.
   - **Campaign barrier kills:** Every Wave 36–38 barrier's campaign orientation dies to `2–5` single swaps (`EXACT`), and all tested barriers with $N \le 171$ admit zero positive-weight swap-stable orientations (`EXACT-BB`).
