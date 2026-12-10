# Companion Paper 2: Global Tree Thresholds (`Theorem P9-5` & `Theorem P9-23`)

Global linear-threshold improvements beating Dippel–Vetta (STACS 2024, $\alpha > 2n$) are packaged as a standalone self-contained companion repository:

- **Companion Paper 2 Repository:** [https://github.com/mfflanag1/network-creation-tree-conjecture-23over18](https://github.com/mfflanag1/network-creation-tree-conjecture-23over18)

### Relationship to Paper 1 & Audit-Scope Distinction
1. **`Theorem P9-5` ($\alpha \ge \frac{4}{3} W \implies$ Tree, arbitrary real $w > 0$, no $\alpha \le 2W$ upper bound):**
   - Independently audited by Opus 5.5 (`FULL_PROOF_AUDIT.md` §5.1) with zero mathematical defects (`1,368` C++17 shortest-cycle orbits with `nmax == 0`, `11,132` exact discharging certificates).
   - Combined with Paper 1's `Theorem UFin-Unrestricted` on $W < \alpha \le 2W$, `Theorem P9-5` alone already closes the $\alpha > 2W$ regime for arbitrary positive real weights $w > 0$ — establishing **unconditional all-degree, arbitrary-real-weight uniform finiteness for every $\alpha > W$**.
2. **`Theorem P9-23` ($\alpha \ge \frac{23}{18} W \approx 1.277778\,W \implies$ Tree, strictly subsuming $\frac{4}{3}W$):**
   - Packaged and self-contained in Companion Paper 2 (`1,368` C++17 cycle orbits with `nmax == 0`, `17,002` exact rational discharging certificates, pure-`Fraction` symbolic analytic checker, `Del`-free `25/22` repair for `C2(h0 = 8)`, and exact `C_14` $\frac{579}{454}$ / `C_15` $\frac{202}{153}$ single-cycle barriers).
   - *Epistemic note:* Companion Paper 2's $\frac{23}{18} W$ `D6D1` sharpening and inlined proofs have passed our full clean-room verification suite (`run_all_verifiers.py --mode full`), but have not yet undergone a separate independent Opus 5.5 audit (unlike `P9-5` at $\frac{4}{3} W$).
