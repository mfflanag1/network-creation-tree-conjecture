# Axiom-to-Theorem Dependency Map — `Theorem UFin-Unrestricted`

This document maps the **exact, independently audited 6-link proof chain** (plus the independent 7th clean-room audit verifier) establishing **100% Unrestricted All-Degree Uniform Finiteness** at $W < \alpha \le 2W$ (arbitrary maximum degree $\Delta(H)$, arbitrary positive real vertex weights $w(z) > 0$ including expanded center-paid one-hop stars, **zero** structural exclusions, **zero** reliance on `444`-row, `gap_shallow.md`, `71-atom`, `c1..c6`, `W3S-2c`, `Conv2`, or `WG-Joint`).

---

## Proof DAG

```mermaid
flowchart TD
    A["Link 1: ufin_01_codex_core_verify.py\n(codex_p9 §§4, 9 — full M2 proof in App. A)\ng(H) >= 8; N <= 31,280 D^4 + 45P;\nK <= 26 D^2; |B_0| <= 4D"] --> B
    A --> C
    A --> E
    B["Link 2: ufin_02_pbc_verify.py\n(gemini_s30_pbc)\nPBC-1: sum X_u <= 6 D^2\nPBC-2M: 2P e_2M <= 5 D^2\nPBC-3D / G4-MarkTree"] --> C
    B --> E
    B --> F
    C["Link 3: ufin_03_gap_constants_verify.py\n(gap_constants l.7-13, l.34 & bstar_counts)\nV23_split (<= 1,000 D^2); 24-row (<= 2e8 D^2);\nm - P <= 139 D^2 + 15 D^3 sqrt(N)"] --> F
    E["Link 5: ufin_05_master_layer_verify.py\n(gemini_s36_ufin Lemmas 2.1 & 2.2)\nExact Master Identity (deg_H on R>=4^(0))\nExact BFS Layer Identity"] --> F
    F["Link 6: ufin_06_unrestricted_verify.py\n(M1-patched + K_5 regression)\n1-Bit ALL-d>=4 Engine (T0a..T4)\nH_light/H_heavy Contraction\n5-Row Stage-A + Stage-B Psi-Telescope\n=> N <= 23.84e9 D^8 + 112.58e9 D^4"] --> G
    D["Link 4: ufin_04_gap_packing_verify.py\n(gap_packing, W < alpha <= 2W)\n2^J 3^{J(J-1)/2} <= N"] --> G
    G["Theorem UFin-Unrestricted\nCrossover at J = 21 (7x margin)\nD <= 78 * 3^20 = 271,969,183,278\nN < 2^339"]
    H["Independent Cross-Check:\nufin_07_independent_audit_verify.py\n(Opus 5.5 from-scratch engine, 133/133 PASS)"] -.-> G
```

---

## Link-by-Link Verified Audit Ledger

| Link | Bundled Verifier | Exact Role & Citations (Post `M1/M2/m1–m4` Remediation) | Scope (Price / Weights / Degrees) | Hostile Audit Verdict |
| :--- | :--- | :--- | :--- | :--- |
| **1** | `verifiers/ufin_01_codex_core_verify.py` | `codex_p9` §4 ($g(H) \ge 8$, plain-text `AUDIT_RIM_DATA`) & §9 ($K \le 26 D^2$, $|B_0| < 4D$, $N \le 31{,}280 D^4 + 45P$ — full first-principles proof in `paper/main.tex` Appendix A; payload spec in `verifiers/CODEX_CORE_PAYLOAD_SPEC.md`) | $\alpha > W$, arbitrary real $w > 0$, all $\Delta(H)$ | **VERIFIED** (`717s` clean-room replay, `exit 0`; M2 & m7 closed) |
| **2** | `verifiers/ufin_02_pbc_verify.py` | `PBC-1` ($\sum X_u \le 6D^2$), `PBC-2M` ($2P\varepsilon_{2M} \le 5D^2$), `PBC-3D` (exact BFS layering) / `G4-MarkTree` | $\alpha \ge W$, arbitrary real $w > 0$, all $\Delta(H)$ | **VERIFIED** (hand + pure verifier) |
| **3** | `verifiers/ufin_03_gap_constants_verify.py` | `gap_constants` l.7–13 (`V23_split` $\le 1{,}000 D^2$, `24-row` $\le 2 \cdot 10^8 D^2$, weight-general!) & `gap_constants` l.34 / `bstar_counts` l.26–30 ($m - P \le 139 D^2 + 15 D^3\sqrt{N}$, `m1` citation fixed!) | $\alpha \ge W$, arbitrary real $w > 0$, all $\Delta(H)$ | **VERIFIED** (pure verifier + `24-row` independent replay) |
| **4** | `verifiers/ufin_04_gap_packing_verify.py` | `gap_packing` purchase packing lower bound $2^J 3^{J(J-1)/2} \le N$ ($p \le 2$ used twice) | **$W < \alpha \le 2W$**, arbitrary real $w > 0$ incl. expanded stars, all $\Delta(H)$ | **VERIFIED** (pure verifier + independent §H check) |
| **5** | `verifiers/ufin_05_master_layer_verify.py` | Wave 36 Lemmas 2.1 & 2.2: Exact Master Identity (exact $\deg_H$ on $R_{\ge 4}^{(0)}$) and Exact BFS Layer Identity | $\alpha \ge W$, arbitrary real $w > 0$, all $\Delta(H)$ | **VERIFIED** (pure verifier + 4,000 random oriented graphs) |
| **6** | `verifiers/ufin_06_unrestricted_verify.py` | `Theorem UFin-Unrestricted` (M1-patched `'O0_cnt': 4` + concrete `K_5` $R_{\ge 4}^{(0)}$ check; `a_0(w)` notation): 1-Bit ALL-$d \ge 4$ engine (`T0a..T4`, `104,382` raw $m=1..3$ profiles), `H_light/H_heavy`, 5-row Stage-A, Stage-B $\Psi$-Telescope, $J = 21$ crossover, `30/30` NC controls | Polynomial all $\alpha > W$; cutoffs $W < \alpha \le 2W$; ALL $\Delta(H)$, ALL $w > 0$ | **VERIFIED** (`102,835` exact assertions, `0` floats, `0` `ast.Div`) |
| **7** | `verifiers/ufin_07_independent_audit_verify.py` | Independent from-scratch clean-room Opus 5.5 engine re-deriving all 8 certs, `24-row`, caps, Stage-A/B, Step-4, `gap_packing`, `K_5`, random girth-8 BFS swap checks (`17,976` pairs), and `S(K_{2,3})/S(K_{3,3})` barrier | Independent cross-check of entire Tier-1 proof | **VERIFIED** (`133/133` PASS, `0` floats, `0` `ast.Div`, `0` I/O) |
