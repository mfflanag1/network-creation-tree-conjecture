# Pre-Public-Release Gate Checklist

**Status:** All automated mathematical, code-remediation, and independent audit checks below are **CLEARED**. Only human-finalization items (Gate 4: choosing final license, reviewing manuscript prose, and authorizing remote push) remain before publishing.

---

## Gate 1 — Hostile End-to-End Proof Audit (`claude_full_audit/`) — **CLEARED**
- [x] `claude_full_audit/FULL_PROOF_AUDIT.md` completed by independent Opus 5.5 `max` effort referee (`0` CRITICAL defects in Tier 1).
- [x] `claude_full_audit/verify_audit.py` passes **`133/133`** (`exit 0`, pure stdlib, `0` floats, `0` `ast.Div`, `0` I/O) and is bundled directly as `verifiers/ufin_07_independent_audit_verify.py`.
- [x] All 7 Tier-1 verifiers + `bstar_junction_verify.py` replayed clean-room under `-I -S -B` (`exit 0`, incl. 12-minute `codex_p9_verify.py`).
- [x] **MAJOR M1 patched:** Replaced `(M0)` $R_{\ge 4}^{(0)}$ coefficient `deg_H + 2` $\to$ `deg_H` (`LHS_A`: $\frac{3}{4}\deg_H$), fixed `'O0_cnt': 4` in `verifiers/ufin_06_unrestricted_verify.py`, and added exact `K_5` $R_{\ge 4}^{(0)}$ regression check (`12 == 12` vs old `14 > 12`). Zero constants changed.
- [x] **MAJOR M2 patched:** Wrote out the complete reconstructed arbitrary-degree derivation of $N \le 31{,}280 D^4 + 45 P$ (`Y_0`, `Y`, matching, discards, `m`, `N <= 2m + 2K + P + B_0`) inline in `paper/main.tex` Appendix A.
- [x] **MINOR m1–m4 patched:** Re-cited $m - P \le 139 D^2 + 15 D^3\sqrt{N}$ to `gap_constants.md` l.34 / `bstar_counts.md` l.26–30 (`m1`), defined local notation cleanly without `gap_shallow` (`m2`), renamed $A_0$-neighbor count $k(w) \to a_0(w)$ (`m3`), and strictly scoped real-weight cutoffs to $W < \alpha \le 2W$ while separating unweighted Dippel–Vetta $\alpha > 2n$ (`m4`).
- [x] **Non-GO Tier-2 files pruned:** Removed `W12-2` (`struct_06_chi0_surfaces_verify.py`, NO-GO due to retracted `W3S-2c` in `W12-1b`) and conditional Tier-2 files (`VT-G4`, `4Ear-Univ`, `G4-Girth2Dm1-All`), leaving **only the 4 unconditional GO Tier-2 closures** (`G4-SubW`, `BIP-G4`, `ET-Bip-Cubic-intPM`, `VT-Cubic-intPM-D<=5`).

## Gate 2 — Counterexample & Tightness Integration (`claude_ce_hunt/`) — **CLEARED**
- [x] Round 1 (`11/11` PASS) + Encore (`CE_ENCORE_REPORT.md`, `verify_ce_encore.py` `97/97` PASS) completed with **zero counterexamples** across all $102{,}039$ $2$-connected girth-$\ge 8$ graphs on $n \le 22$ and $3{,}891$ mixed-degree $\Delta \in \{4, 5\}$ blocks ($n \le 50$).
- [x] Exact infinite-family $S(K_{p,q})$ hand proof + single-edge closed form $\alpha_1^*(p, q)/W > 1$ + $S(K_{3,3}) / S(K_{2,3})$ boundary tightness bundled in pure-stdlib `verifiers/barrier_01_skpq_tightness_verify.py` (`3,675` exact assertions, `0` floats, `0` `ast.Div`, `0` I/O).
- [x] `GH(2,2)` / `Tutte+2` refutation of `SWP-Diam4` and replacement Conjecture `SWP-Girth` ($g \ge 2D - 2$) documented accurately in `paper/main.tex` and `proofs/03_structural_and_barriers/OVERVIEW.md`.

## Gate 3 — Self-Contained Manuscript & Artifact Verification — **CLEARED**
- [x] `paper/main.tex` written out into a complete self-contained manuscript (all sections + Appendix A with full M2 derivation, `M1`/`m1`–`m4` applied, zero TODO stubs).
- [x] `paper/main.tex` compiled via `pdflatex + bibtex + pdflatex + pdflatex` to `paper/main.pdf` with **zero errors and zero LaTeX warnings**.
- [x] `python3 -I -S -B run_all_verifiers.py --check-only --all` passes `10/10` (AST purity + exact SHA-256 manifest match).
- [x] `python3 -I -S -B run_all_verifiers.py --fast` passes `9/9` live (and `ufin_01_codex_core_verify.py` passed clean-room in `claude_full_audit/replay_logs/`).

## Gate 4 — Final Human Review & Release Sign-Off — **CLEARED**
- [x] `paper/main.pdf` reviewed and author/acknowledgment block & `CITATION.cff` finalized.
- [x] Dual `LICENSE` finalized (MIT License for verification code; CC-BY-4.0 for manuscript & proof documentation).
- [x] Zero private local paths verified across repository (`grep` check clean).
- [x] Public GitHub release authorized and published.
