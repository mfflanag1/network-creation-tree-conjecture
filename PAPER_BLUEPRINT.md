# Paper Blueprint — Tree Conjecture in Sum Network Creation Games ($\alpha > n$)

This blueprint lays out the cleanest publication architecture for turning our verified results into **referee-ready, top-venue TCS / Algorithmic Game Theory papers** once `claude_full_audit/` clears `RELEASE_GATE_CHECKLIST.md`.

---

## Strategic Recommendation: Two Focused Papers vs. One Monograph

### Option A — Two Focused Papers Sharing One Verification Repo (**Recommended**)
Top TCS venues (STOC / FOCS / SODA / EC / JACM) reward **short, crystal-clear, self-contained proofs** where a referee can verify every step end-to-end without drowning in 150 pages of disjoint case analyses. Splitting cleanly gives **two independent headline papers**:

1. **Paper 1 (Flagship — STOC / FOCS / JACM target):**
   *Title:* **"Uniform Finiteness for the Tree Conjecture in Network Creation Games"**
   - **Core Theorem:** `Theorem UFin-Unrestricted` — for every finite $2$-connected equilibrium block $H$ of arbitrary maximum degree $\Delta(H)$ and arbitrary positive real vertex weights $w > 0$ (including expanded center-paid one-hop stars), $N \le 23.84 \times 10^9 D^8 + 112.58 \times 10^9 D^4$ at all $\alpha > W$, and $D \le 78 \cdot 3^{20} = 271{,}969{,}183{,}278$, $N < 2^{339}$ across $W < \alpha \le 2W$ (hence **Uniform Finiteness across ALL $\alpha > n$** in the unweighted game via Dippel–Vetta $\alpha > 2n$).
   - **Why referees will love it:**
     - **Ultra-light computer assistance:** ONLY 8 tiny pure-integer certificates (`T0a, T0b, B23, B24, T1..T4`, $4\text{--}29$ terms each) + the 24-row cubic certificate; entire Tier-1 verification chain runs in **pure stdlib Python (`int`/`Fraction`, zero floats) in ~20 seconds**!
     - **Sharpness companion section:** Incorporates the exact $S(K_{3,3})$ boundary NE at $\alpha = W$ (tight to $\varepsilon$), the $S(K_{2,3}) / S(K_{3,3})$ single-edge insufficiency barrier ($\alpha/W \to 7/4, 5/3$), the exact infinite-family algebraic $S(K_{p,q})$ non-existence theorem (`Clone-Pair` + `FO-Pair`), and the `1/3 : 2/3` infinite $V_1^{(4)}$-tree local impossibility law explaining *why* bypassing $V_1^{(4)}$ via `W'_k := W_k \ A_0` was mathematically essential.
   - **Target length:** ~25–30 pages main text + 10–15 pages self-contained appendices (embedding all upstream lemmas from `codex_p9` §§4, 9, `PBC-1/2M/3D`, `gap_constants`, and `gap_packing` in ONE unified notation!).

2. **Paper 2 (Companion — SODA / EC / TALG / SIDMA target):**
   *Title:* **"Breaking the $2n$ Barrier: The Tree Conjecture at $\alpha \ge \frac{23}{18} n$ and Exact Structural Closures at $\alpha > n$"**
   - **Core Theorems:**
     - `Theorem P9-5` ($\alpha \ge \frac{4}{3} n$) and `Theorem P9-23` ($\alpha \ge \frac{23}{18} n \approx 1.2778\,n$) — closing $72.2\%$ of the gap between Dippel–Vetta (STACS 2024, $2n$) and the Tree Conjecture ($n$).
     - Exact zero-cutoff structural closures at all $\alpha > W$, all $w > 0$: Euler characteristic $\chi \ge 0$ surfaces ($S^2, \mathbb{RP}^2, T^2, K^2$), average degree $\bar{d} \ge 4$ (`G4-SubW`), bipartite $\delta \ge 3$ (`BIP-G4`), vertex-transitive $d \ge 3$ (`VT-G4`), regular $g \ge 2D - 1$ (`G4-Girth2Dm1-All`), and universal $\ge 4$-ear exclusion (`Theorem 4Ear-Univ`).
   - **Why separating works:** The $\frac{23}{18} n$ proof uses a completely different toolkit (high-girth cycle LP + bottom-up pod discharging + larger certificate tables), whereas Paper 1 is pure mark-forest / 1-bit Boolean Farkas / $\Psi$-telescope / purchase packing!

### Option B — Single Unified Monograph / arXiv Preprint
Combine Paper 1 + Paper 2 into one comprehensive preprint (`~55–65` pages) on arXiv, then submit Paper 1 and Paper 2 separately to conferences/journals (or submit the full unified manuscript to JACM / Combinatorica).

---

## Section-by-Section Blueprint for Paper 1 (`paper/main.tex`)

| Section | Title | Est. Pages | Key Contents & Figures |
| :--- | :--- | :---: | :--- |
| **§1** | Introduction, Main Theorems & Literature Context | 4 | Tree Conjecture history (`2003 -> 2024`), exact statement of Theorem 1 (`UFin-Unrestricted`), Corollary 1 (unweighted all $\alpha > n$), Theorem 2 (Sharpness & Single-Edge Barrier), technical overview of the 4-piece proof & honest open gap ($21 \le |V(H)| < 2^{339}$). |
| **§2** | Model, Folded Weights, Star Expansion & Preliminaries | 3 | Exact unilateral sum NCG definition; folded-weight block reduction $W = \sum_z w(z)$ with **expanded center-paid one-hop star invariance**; unified notation table ($D, e_q, \mathcal{P}, P, m, K, B_0, \mathcal{F}, F, V_i^{(d)}, W^\dagger, \tau_v, E_u, X_u$). |
| **§3** | Global Foundation & Mark-Forest Bounds (Self-Contained Upstream Core) | 5 | Inline self-contained proofs (or clean citations to Appendix A) of: $g(H) \ge 8$; global bounds $N \le 31{,}280 D^4 + 45 P$, $m - P \le 139 D^2 + 15 D^3\sqrt{N}$, $K \le 26 D^2$, $|B_0| \le 4D$; `PBC-1` ($\sum X_u \le 6D^2$), `PBC-2M` ($2P\varepsilon_{2M} \le 5D^2$), `PBC-3D` / `G4-MarkTree`; `V23_split` & `24-row` cubic intermediary lemma; All-Degree Master & BFS Layer Identities. |
| **§4** | Why Local $V_1^{(4)}$ Elimination Fails: `2-Swap` Dominance & the `1/3:2/3` Tree Law | 3 | Star invariance of 0-price `2-Swaps`, sharp straddling bound $\max(r_1, r_2)$, pointwise dominance by `PBC-2M`, and exact 12-point `1/3 : 2/3` 2-periodic `Type-A/B` probability law on the infinite 3-regular $V_1^{(4)}$ tree. *(Figure 1: Depth-2 $V_1^{(4)}$ star & Type-A/B marginal flow.)* |
| **§5** | Unified 1-Bit ALL-$d \ge 4$ Boolean Reduction & Eight Pure-Integer Certificates | 5 | Proof of Lemma 3.1 (pointwise 4-case bound for $\delta_m$ + $S_m(bp)$); why $m / k(l) \le 1$ averaging eliminates all $O(d)$ blowup on heavy hubs; complete explicit listing of all 8 pure-integer certificates (`T0a, T0b, B23, B24, T1, T2, T3, T4`) + `T0a` 5-line hand proof; exact `D^2` cap derivation (`bad4 <= 11,105 D^2 + 2|B_0|`, heavy hub caps). *(Table 1: All 8 certs with exact sizes, gaps, $U_{\text{core}}$, $c_S$, caps.)* |
| **§6** | Generalized Subforest Contraction, 5-Row Stage-A Collapse & Stage-B $\Psi$-Telescope | 5 | `H_good / H_light / H_heavy` partition; 4-line proof of $|A_{\text{rem}}| \le F + \sum_{H_{\text{core}}}(\deg_H - d_{\text{dir}} - 1)$; `H2a` & `H2b` case exhaustion; exact 5-row Stage-A Collapse ($\ge +\frac{1}{4}$ on all 18 classes); Stage-B $\Psi$-Telescope on $W'_k := W_k \setminus A_0$ (showing $4 - \deg_H(w) = 0$ annihilates all degree-4 vertices including $V_1^{(4)}$!); exact $M = 24$ absorption; explicit polynomial $N \le 23.84 \times 10^9 D^8 + 112.58 \times 10^9 D^4$. *(Figure 2: `Deg5V14ShrinkRing(303)` bypass diagram.)* |
| **§7** | Purchase Packing Crossover ($J = 21$) & Sharpness Barriers | 4 | Self-contained proof of purchase packing $2^J 3^{J(J-1)/2} \le N$ at $W < \alpha \le 2W$; exact integer crossover at $J = 21$ ($7\times$ margin) giving $D \le 78 \cdot 3^{20}$, $N < 2^{339}$; sharpness via $S(K_{3,3})$ boundary NE ($\alpha = W$), single-edge insufficiency ($S(K_{2,3}), S(K_{3,3})$), infinite $S(K_{p,q})$ kill (`Clone-Pair` + `FO-Pair`), and $n \le 20$ exhaustive check (`0 / 7,268`). |
| **§8** | Verification Artifact, Open Problems & Conclusion | 2 | Reproducibility guide (`python3 -I -S -B run_all_verifiers.py`), AST purity guarantee (`0` floats, `0` external I/O), active negative/tamper controls (`NC-01..NC-30`), and crisp open problems: closing $21 \le |V(H)| < 2^{339}$ on $(n, \frac{23}{18}n)$ and testing pure-`SWP` diameter/generalized-polygon rigidity. |
| **App. A** | Self-Contained Proofs of Upstream Global & Packing Lemmas | 10–15 | Complete inline proofs of `codex_p9` §§4, 9, `PBC-1/2M/3D`, `gap_constants` (`24-row` & `V23_split`), and `gap_packing` in unified notation — zero external pointers needed! |

---

## Immediate Execution Order Once Both Claude Panes Finish
1. **Ingest `claude_full_audit/FULL_PROOF_AUDIT.md`:** Patch EVERY `CRITICAL` or `MAJOR` finding immediately (either directly or with a targeted surgical verification fix) until the hostile auditor gives an unconditional **GO**.
2. **Ingest `claude_ce_hunt/CE_ENCORE_REPORT.md`:** Copy the exact rational `S(K_{p,q})` & boundary-NE verifier into `verifiers/barrier_01_skpq_tightness_verify.py`, add it to `MANIFEST.sha256` & `run_all_verifiers.py`, and record final Section 7 numbers.
3. **Flesh out `paper/main.tex`:** Convert the skeleton into the complete self-contained LaTeX manuscript (compiling cleanly to PDF via `pdflatex` + `bibtex`).
4. **Publish:** Initialize clean `git` history inside `paper_repo_draft/`, push to public GitHub repository, and post preprint to arXiv!
