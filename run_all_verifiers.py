#!/usr/bin/env python3
"""
Clean-room verification runner, AST purity auditor, and SHA-256 manifest checker
for the Problem 9 (Tree Conjecture at alpha > W) UNCONDITIONAL-GO verification suite.

Every bundled module is 100% pure Python standard library, exact int/Fraction arithmetic
(zero floating-point literals, zero external file I/O, zero banned calls).

Usage:
  python3 -I -S -B run_all_verifiers.py --tier ufin-fast   # Tier-1 core + independent audit (~45s)
  python3 -I -S -B run_all_verifiers.py --tier ufin        # Full Tier-1 chain incl. codex_p9 (~12m)
  python3 -I -S -B run_all_verifiers.py --tier barrier     # S(K_{p,q}) infinite theorem & tightness (<1s)
  python3 -I -S -B run_all_verifiers.py --tier struct      # Audit-GO structural closures (~5s)
  python3 -I -S -B run_all_verifiers.py --fast             # Everything except 12m ufin_01 (~50s)
  python3 -I -S -B run_all_verifiers.py --all              # ALL 10 modules
  python3 -I -S -B run_all_verifiers.py --check-only --all # Instant AST purity + SHA-256 check
"""

import ast
import hashlib
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
VERIFIERS_DIR = os.path.join(ROOT, "verifiers")
MANIFEST_PATH = os.path.join(ROOT, "MANIFEST.sha256")

SUITES = {
    "ufin-fast": [
        ("ufin_02_pbc_verify.py", "PBC-1, PBC-2M, PBC-3D / G4-MarkTree", False),
        ("ufin_03_gap_constants_verify.py", "V23_split & 24-row constants (gap_constants)", False),
        ("ufin_04_gap_packing_verify.py", "Purchase packing 2^J 3^{J(J-1)/2} <= N (gap_packing)", True),
        ("ufin_05_master_layer_verify.py", "All-Degree Master & Layer Identities (Wave 36)", False),
        ("ufin_06_unrestricted_verify.py", "Theorem UFin-Unrestricted (M1-patched + K_5 regression)", False),
        ("ufin_07_independent_audit_verify.py", "Independent clean-room Opus 5.5 audit engine (133/133)", False),
    ],
    "ufin": [
        ("ufin_01_codex_core_verify.py", "Codex Core: g >= 8 & global counts (codex_p9 §§4, 9)", True),
        ("ufin_02_pbc_verify.py", "PBC-1, PBC-2M, PBC-3D / G4-MarkTree", False),
        ("ufin_03_gap_constants_verify.py", "V23_split & 24-row constants (gap_constants)", False),
        ("ufin_04_gap_packing_verify.py", "Purchase packing 2^J 3^{J(J-1)/2} <= N (gap_packing)", True),
        ("ufin_05_master_layer_verify.py", "All-Degree Master & Layer Identities (Wave 36)", False),
        ("ufin_06_unrestricted_verify.py", "Theorem UFin-Unrestricted (M1-patched + K_5 regression)", False),
        ("ufin_07_independent_audit_verify.py", "Independent clean-room Opus 5.5 audit engine (133/133)", False),
    ],
    "barrier": [
        ("barrier_01_skpq_tightness_verify.py", "Infinite S(K_{p,q}) Theorem & Multi-Edge Sharpness Barrier", False),
    ],
    "struct": [
        ("struct_01_g4_subw_bip_verify.py", "Audit-GO: G4-SubW (d_bar >= 4) & BIP-G4 (bipartite delta >= 3)", False),
        ("struct_02_cubic_bi_vt_verify.py", "Audit-GO: ET-Bip-Cubic-intPM & VT-Cubic-intPM-D<=5", False),
    ],
}

BANNED_CALLS = {
    "eval", "exec", "compile", "open", "__import__",
    "getattr", "setattr", "delattr", "globals", "locals", "float", "round",
}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(65536)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def load_manifest():
    if not os.path.exists(MANIFEST_PATH):
        return {}
    out = {}
    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            digest, rel = line.split(None, 1)
            out[rel.strip()] = digest.strip()
    return out


def audit_ast(path, allow_fraction_div=False):
    with open(path, "r", encoding="utf-8") as f:
        src = f.read()
    tree = ast.parse(src, filename=path)
    floats = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, float)]
    divs = [
        n.lineno
        for n in ast.walk(tree)
        if (isinstance(n, ast.BinOp) and isinstance(n.op, ast.Div))
        or (isinstance(n, ast.AugAssign) and isinstance(n.op, ast.Div))
    ]
    banned = [
        (n.lineno, n.func.id)
        for n in ast.walk(tree)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in BANNED_CALLS
    ]
    if floats:
        raise AssertionError(f"Float literals found at lines {floats[:5]} in {path}")
    if divs and not allow_fraction_div:
        raise AssertionError(f"ast.Div found at lines {divs[:5]} in {path}")
    if banned:
        raise AssertionError(f"Banned calls found {banned[:5]} in {path}")
    return len(src.splitlines()), len(src.encode("utf-8")), len(divs)


def main():
    args = sys.argv[1:]
    check_only = "--check-only" in args
    if "--all" in args:
        selected = SUITES["ufin"] + SUITES["barrier"] + SUITES["struct"]
    elif "--fast" in args:
        selected = SUITES["ufin-fast"] + SUITES["barrier"] + SUITES["struct"]
    elif "--tier" in args:
        idx = args.index("--tier")
        tier = args[idx + 1]
        if tier not in SUITES:
            print(f"Unknown tier: {tier}. Choose from: {list(SUITES.keys())}", file=sys.stderr)
            sys.exit(2)
        selected = SUITES[tier]
    else:
        selected = SUITES["ufin-fast"] + SUITES["barrier"]

    manifest = load_manifest()
    total_start = time.monotonic()
    print(f"Running Problem 9 verification suite ({len(selected)} modules, check_only={check_only})", flush=True)
    print("-" * 92, flush=True)

    for fname, desc, allow_div in selected:
        fpath = os.path.join(VERIFIERS_DIR, fname)
        rel = os.path.join("verifiers", fname)
        if not os.path.exists(fpath):
            raise FileNotFoundError(f"Missing verifier: {fpath}")
        digest = sha256_file(fpath)
        if rel in manifest and manifest[rel] != digest:
            raise AssertionError(f"SHA-256 mismatch for {rel}: expected {manifest[rel]}, got {digest}")
        lines, nbytes, ndivs = audit_ast(fpath, allow_fraction_div=allow_div)

        if check_only:
            print(f"[AUDIT PASS] {fname:38s} {lines:5d}L {nbytes:7d}B div={ndivs} sha256={digest[:12]}  {desc}", flush=True)
            continue

        t0 = time.monotonic()
        proc = subprocess.run(
            [sys.executable, "-I", "-S", "-B", fpath],
            capture_output=True,
            text=True,
            check=False,
        )
        dt = time.monotonic() - t0
        if proc.returncode != 0:
            print(f"[FAIL] {fname} (exit {proc.returncode}, {dt:.2f}s)", file=sys.stderr, flush=True)
            print(proc.stdout, file=sys.stderr, flush=True)
            print(proc.stderr, file=sys.stderr, flush=True)
            sys.exit(proc.returncode)
        print(f"[PASS] {fname:38s} {dt:6.2f}s  {lines:5d}L  sha256={digest[:12]}  {desc}", flush=True)

    total_dt = time.monotonic() - total_start
    print("-" * 92, flush=True)
    print(f"ALL {len(selected)} MODULES PASSED (total wall: {total_dt:.2f}s).", flush=True)


if __name__ == "__main__":
    main()
