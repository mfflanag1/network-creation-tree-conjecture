# Uniform Finiteness and Multi-Edge Sharpness Barriers for the Tree Conjecture in Network Creation Games

> **AUDIT STATUS: INDEPENDENTLY AUDITED & REMEDIATED (v1.1 — 10/10 BUNDLED VERIFIERS ZERO-ASTERISK GO)**  
> An independent hostile clean-room audit (`verifiers/ufin_07_independent_audit_verify.py`, `133/133` PASS) re-derived and replayed every certificate, cap, constant, and upstream verifier of `Theorem UFin-Unrestricted`. All write-up and packaging remediations (`M1`: exact `(M0)` $R_{\ge 4}^{(0)}$ coefficient $\deg_H$ + `K_5` regression check; `M2`: complete first-principles derivation of $Y$, matching, $m$, $B_0 < 4D$, and $N \le 31{,}280 D^4 + 45 P$ in Appendix A; `m1`–`m5` scope/citation fixes; `m7`: payload specification for `ufin_01` in `verifiers/CODEX_CORE_PAYLOAD_SPEC.md`; full inline proofs of all four GO structural closures in Appendix B & `proofs/03_structural_and_barriers/TIER2_GO_PROOFS.md`) are integrated directly in this repository, and all non-GO / conditional results and stale drafting blueprints have been removed. See [`RELEASE_GATE_CHECKLIST.md`](RELEASE_GATE_CHECKLIST.md) for the full audit record.

---

## Overview

In the unilateral sum Network Creation Game of Fabrikant, Luthra, Maneva, Papadimitriou, and Shenker (PODC 2003), $n$ players purchase undirected links at unit price $\alpha > 0$ to minimize link cost plus sum of shortest-path distances. The **Tree Conjecture** asserts that for every $\alpha > n$, every pure Nash equilibrium is a tree — equivalently, folding attached trees into arbitrary positive real vertex weights $w : V(H) \to \mathbb{R}_{>0}$ with $W = \sum_{z \in V(H)} w(z)$, no finite $2$-connected cyclic block $H$ survives at $\alpha > W$.

Published bounds progressed from $O(n)$ (Albers et al. 2006) $\to 273n$ (Mihalák–Schlegel 2010) $\to 65n$ (Mamageishvili–Mihalák–Müller 2015) $\to 17n$ (Bilò–Lenzner, SODA 2018 / TALG 2020) $\to 2n$ (Dippel–Vetta, STACS 2024).

This repository bundles the **self-contained LaTeX manuscript** (`paper/main.tex` $\to$ `paper/main.pdf`) and **10 zero-dependency, pure-Python (`int`/`Fraction`, zero floats, zero external file I/O) verification modules** covering three independently audited pillars:

### 1. Main Theorem A — Unrestricted All-Degree Uniform Finiteness (`Theorem UFin-Unrestricted`)
For **every** finite simple $2$-connected equilibrium block $H$ of **arbitrary maximum degree $\Delta(H)$** and **arbitrary positive real vertex weights $w : V(H) \to \mathbb{R}_{>0}$** (preserving expanded center-paid one-hop stars), with **zero structural exclusions**:
- **Universal All-Degree Polynomial (all $\alpha > W$):**
  $$N \;\le\; 23{,}841{,}290{,}040\,D^8 + 112{,}580{,}911{,}844\,D^4.$$
- **Unconditional Uniform Finiteness Cutoff ($W < \alpha \le 2W$, crossover at $J = 21$ with $7\times$ margin):**
  $$D \;\le\; 78 \cdot 3^{20} \;=\; 271{,}969{,}183{,}278, \qquad N \;<\; 2^{339}.$$
- **Unweighted Consequence (all $\alpha > n$):** Combined with Dippel–Vetta ($\alpha > 2n$ in the ordinary unweighted game), **only finitely many $2$-connected block topologies can ever occur in any pure Nash equilibrium at any $\alpha > n$**, uniformly over all $n$ and all attached trees. *(For arbitrary real weights $w > 0$, the explicit cutoffs on $D$ and $N$ are proved on $W < \alpha \le 2W$, while the polynomial $N \le O(D^8)$ holds for all $\alpha > W$.)*

### 2. Main Theorem B — Infinite-Family $S(K_{p,q})$ Non-Existence & Multi-Edge Sharpness Barriers
- **Exact Infinite Theorem (`barrier_01_skpq_tightness_verify.py`):** For **all $p, q \ge 2$**, **all $\alpha > 0$**, **all positive real $w > 0$**, and **every orientation**, the $1$-subdivision $S(K_{p,q})$ admits **no Nash equilibrium** — proved algebraically using only price-neutral deviations (two single swaps forcing relay-owns-both `RR`, plus one `Clone` 2-swap pair summing to $-2(\rho_u + \rho_v) < 0$).
- **Exact Single-Edge Insufficiency & $\alpha = W$ Tightness:**
  - The closed-form single-edge supremum $\alpha_1^*(p, q)/W$ exceeds $1$ for **every $p, q \ge 3$** ($5/3$ for $S(K_{3,3})$, $3/2$ for $S(K_{4,4})$, $(pq - p - q - 8)/(pq - 2p - 2q)$ for $p, q \ge 5$) and reaches $7/4$ for $S(K_{2,3}) = \theta(4,4,4)$, proving single-edge `SWP/DEL/BUY` inequalities alone cannot exclude even this infinite family above $\alpha > W$.
  - With hub weight $1$ and relay weight $0$, $S(K_{3,3})$ is an exact full Nash equilibrium for all $\alpha \in [W/2, W]$; pushing $\alpha = W + \varepsilon$ gives relocation gain $+\varepsilon$, and raising relay weight to $r > 0$ gives clone gain $+2r$ at every $\alpha$.
- **Exhaustive & Empirical Benchmarks (from `claude_ce_hunt/`):** Zero full-NE counterexamples across **all $102{,}039$ $2$-connected girth-$\ge 8$ graphs on $n \le 22$** ($7{,}268$ for $n \le 20$ + $94{,}771$ for $n = 21\text{--}22$, exact) and $3{,}891$ mixed-degree ($\Delta \in \{4, 5\}$, $n = 21\text{--}50$) blocks; exact refutation of `SWP-Diam4` via `GH(2,2)` (126v, girth 12, diam 6 — killed for full NE at all $\alpha, w > 0$ in its natural orientation) and two `Tutte+2` graphs (32v, girth 8, diam 5), prompting Conjecture `SWP-Girth` ($g \ge 2D - 2$).

### 3. Main Theorem C — Audit-GO Structural Closures at $\alpha \ge W$ (All $w > 0$)
Only theorems receiving an **unconditional GO** in the hostile audit are bundled here, with **complete self-contained proofs** in `paper/main.tex` Appendix B and [`proofs/03_structural_and_barriers/TIER2_GO_PROOFS.md`](proofs/03_structural_and_barriers/TIER2_GO_PROOFS.md) (including `G4-Dist` and `G4-Pair-Master`):
- **`G4-SubW`** (all blocks with average degree $\bar{d}(H) \ge 4$; at $t = 1$, a corollary of $|E| \le 2N - 2$) and **`BIP-G4`** (all bipartite blocks with $\delta(H) \ge 3$) — `verifiers/struct_01_g4_subw_bip_verify.py`.
- **`ET-Bip-Cubic-intPM`** (all bi-transitive bipartite cubic blocks) and **`VT-Cubic-intPM-D<=5`** (all vertex-transitive cubic blocks of $D \le 5$, a finite family $N \le 94$) — `verifiers/struct_02_cubic_bi_vt_verify.py`.

*(Companion threshold improvements are published in **Companion Paper 2**: [`network-creation-tree-conjecture-23over18`](https://github.com/mfflanag1/network-creation-tree-conjecture-23over18), which establishes $\alpha \ge \frac{23}{18} W \implies$ Tree with zero $\alpha \le 2W$ upper bound for arbitrary real $w > 0$. Note on audit scope: the $\alpha \ge \frac{4}{3}W$ specialization `Theorem P9-5` — which already closes $\alpha > 2W$ for arbitrary real weights $w > 0$ — was independently audited with zero mathematical defects, whereas the $\frac{23}{18} W$ `D6D1` sharpening in Companion Paper 2 has not yet undergone that separate Opus 5.5 audit; see [`proofs/02_threshold_23over18/OVERVIEW.md`](proofs/02_threshold_23over18/OVERVIEW.md).)*

---

## Honest Open Scope (Remaining Gap for the Full Tree Conjecture)
- Closing the **exact** Tree Conjecture (zero cyclic blocks of *any* size) reduces to eliminating cyclic blocks in the finite range **$23 \le |V(H)| < 2^{339}$** within the price window **$n < \alpha < \frac{4}{3} n$** (or $\frac{23}{18}n$ in Companion Paper 2), outside already-closed structural families.
- Extending the real-weight finite cutoff past $\alpha > 2W$ (where our polynomial $N \le O(D^8)$ already holds unconditionally) remains separate from the unweighted Dippel–Vetta theorem.

---

## Quickstart: Clean-Room Verification

Requires **only Python 3.10+ standard library** (zero third-party libraries, zero float literals, zero disk/network reads inside verifiers):

```bash
# Instant AST purity + SHA-256 manifest audit of ALL 10 bundled verifiers (~3s)
python3 -I -S -B run_all_verifiers.py --check-only --all

# Fast full suite: Tier-1 core + Independent Opus 5.5 audit (133/133) + S(K_{p,q}) barrier + GO structural closures (~50s)
python3 -I -S -B run_all_verifiers.py --fast

# Complete suite including 6,655-line ufin_01_codex_core_verify.py (~13 min)
python3 -I -S -B run_all_verifiers.py --all
```

---

## Repository Layout

```text
.
├── README.md                                     # Project overview, audit status & quickstart
├── RELEASE_GATE_CHECKLIST.md                     # Release & v1.1 audit-remediation ledger
├── MANIFEST.sha256                               # SHA-256 manifest for all 10 bundled verifiers
├── run_all_verifiers.py                          # Clean-room runner + AST purity & SHA-256 auditor
├── CITATION.cff / LICENSE / .gitignore
├── paper/
│   ├── main.tex                                  # Self-contained LaTeX manuscript (App. A M2 + App. B GO proofs)
│   ├── main.pdf                                  # Compiled zero-warning PDF
│   └── references.bib                            # Literature bibliography (2003–2024)
├── proofs/
│   ├── 01_uniform_finiteness/DEPENDENCY_MAP.md   # Axiom-to-theorem DAG + audit verification ledger
│   ├── 02_threshold_23over18/OVERVIEW.md         # Companion Paper 2 link & audit-scope note
│   └── 03_structural_and_barriers/
│       ├── OVERVIEW.md                           # Summary table & S(K_{p,q})/GH(2,2) barriers
│       └── TIER2_GO_PROOFS.md                    # Complete proofs of all 4 GO structural closures + Pair-Master
└── verifiers/
    ├── CODEX_CORE_PAYLOAD_SPEC.md                # Embedded data & base32+lzma census spec for ufin_01 (m7)
    ├── ufin_01_codex_core_verify.py              # Tier 1: g >= 8 & global counts (codex_p9 §§4, 9)
    ├── ufin_02_pbc_verify.py                     # Tier 1: PBC-1, PBC-2M, PBC-3D / G4-MarkTree
    ├── ufin_03_gap_constants_verify.py           # Tier 1: V23_split & 24-row constants
    ├── ufin_04_gap_packing_verify.py             # Tier 1: Purchase packing 2^J 3^{J(J-1)/2} <= N
    ├── ufin_05_master_layer_verify.py            # Tier 1: All-Degree Master & Layer Identities
    ├── ufin_06_unrestricted_verify.py            # Tier 1: Theorem UFin-Unrestricted (M1-patched + K_5 check)
    ├── ufin_07_independent_audit_verify.py       # Tier 1: Independent from-scratch Opus 5.5 audit (133/133)
    ├── barrier_01_skpq_tightness_verify.py       # Barriers: Infinite S(K_{p,q}) Theorem & alpha=W tightness
    ├── struct_01_g4_subw_bip_verify.py           # Tier 2 (GO): G4-SubW (d_bar >= 4) & BIP-G4 (bip delta >= 3)
    └── struct_02_cubic_bi_vt_verify.py           # Tier 2 (GO): ET-Bip-Cubic-intPM & VT-Cubic-intPM-D<=5
```
