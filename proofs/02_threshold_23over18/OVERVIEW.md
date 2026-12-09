# Global Tree Thresholds: `Theorem P9-5` ($\alpha \ge \frac{4}{3} n$) & `Theorem P9-23` ($\alpha \ge \frac{23}{18} n$)

This directory tracks the integration of our unconditional global Tree Conjecture threshold improvements beating Dippel–Vetta (STACS 2024, $\alpha > 2n$):

1. **`Theorem P9-5` ($\alpha \ge \frac{4}{3} n$, every pure Nash equilibrium is a tree):**
   - **Proof architecture:**
     - $\alpha > 2n$: Dippel–Vetta (STACS 2024).
     - $\frac{4}{3}n \le \alpha \le 2n$: Shortest-cycle exclusion ($\operatorname{girth}(H) \ge 15$ via $1{,}368$ exact cycle-LP certificates across $942{,}420$ profiles) $\implies h^* = 7$ $\implies$ exact profile-LP + bottom-up inductive pod discharging ($11{,}132$ exact pure-Python discharging certificates + $10$ symbolic unbounded tails).
   - **Master source record:** `PROBLEM-9-PROOFS-2026-11-28.md` §1.
2. **`Theorem P9-23` ($\alpha \ge \frac{23}{18} n \approx 1.277778\,n$, every pure Nash equilibrium is a tree):**
   - Closes $72.2\%$ of the gap from Dippel–Vetta ($2n$) down to the Tree Conjecture ($n$), within $0.00245\,n$ of the single-cycle $C_{14}$ floor $\frac{579}{454}$.
   - **Master source record:** `PROBLEM-9-PROOFS-2026-11-28.md` §11.1 (`p9_23over18_verify.py`, `p9_23over18_structural_audit.md`).

## Packaging Action Prior to Public Release
- Pending Tier-2 hostile audit (`claude_full_audit/FULL_PROOF_AUDIT.md`), decide whether to:
  - Keep `Theorem P9-5` / `P9-23` in **Companion Paper 2** (with its own dedicated verifier folder bundling the JSON certificate archives cleanly), leaving **Paper 1** ultra-lean and 100% pure-Python (`< 20s` total verification for `Theorem UFin-Unrestricted`), **OR**
  - Bundle both into one unified repository with a `--tier threshold` target in `run_all_verifiers.py`.
