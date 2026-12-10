# Embedded Data & Payload Specification for `ufin_01_codex_core_verify.py` (Audit Item `m7`)

This note documents every embedded data block inside `verifiers/ufin_01_codex_core_verify.py` (`6,655` lines, `500,327` bytes, SHA-256 `15c58bf7976fe6576dbf63a2ffcf70cc165db42c8c7a89f82b6921c8099ffbf6`), closing audit item **`m7`**.

---

## 1. Critical-Path Data for `Theorem UFin-Unrestricted` (100% Plain-Text Python Literals)

None of the data used on the critical path of `Theorem UFin-Unrestricted` (specifically $\operatorname{girth}(H) \ge 8$ at $\alpha \ge W$ and finite fixtures for the global counts $K \le 26 D^2$, $|B_0| < 4D$, $N \le 31{,}280 D^4 + 45P$) is compressed or obfuscated:

| Symbol | Location in `ufin_01_codex_core_verify.py` | Format | Mathematical Contents |
| :--- | :--- | :--- | :--- |
| `SALE_DATA` | Line `421` | Plain-text nested Python list (`['N', u, v, left, right]` / `['L', terms]`) | Exact decision tree of finite-case sale certificates used in the local structural fixtures |
| `AUDIT_RIM_DATA` | Lines `2615`–`2617` (`check_rim_certificates`) | Plain-text Python dict `{ownership_word: (den, top, [(mult, u, sold_tuple, buy_target), ...])}` | Exact integer Farkas dual certificates for every dihedral ownership orbit of shortest cycles $C_3 \dots C_7$, proving $\operatorname{girth}(H) \ge 8$ at $\alpha \ge W$ for arbitrary positive real weights $w > 0$ |

---

## 2. Single Compressed Payload (Off the `UFin-Unrestricted` Critical Path)

There is **exactly one** compressed string literal anywhere in `ufin_01_codex_core_verify.py`:

- **Function:** `census_sales_through_42()` (lines `4926`–`5861`)
- **Encoded literal:** `encoded` at lines `4931`–`5833`
- **Encoding:** Standard RFC 4648 Base32 (`base64.b32decode`) wrapping an LZMA stream (`lzma.decompress`), yielding ASCII text
- **Verified decoded SHA-256 (asserted on line `5835`):**
  ```text
  ba7de96c0d33267f6573738806f81dadc75c7a69ea708ed2bc00500a2f04d41e
  ```
- **Contents:** `4,510` distinct ASCII `graph6` strings (one per line) enumerating the published cubic girth-$\ge 8$ graph census on orders $n \le 42$ (`n = 30: 1`, `34: 1`, `36: 3`, `38: 13`, `40: 155`, `42: 4,337`; checked directly on lines `5837`–`5852`). This census replay accompanies the cubic order-$\le 42$ benchmark in `codex_p9` §8 and is **not** required for `Theorem UFin-Unrestricted` (whose girth-$\ge 8$ input comes solely from the plain-text `AUDIT_RIM_DATA` duals and whose $N \le 31{,}280 D^4 + 45P$ bound is proved completely inline in `paper/main.tex` Appendix A).

### One-Line Inspection Command (Read-Only, Pure Stdlib)

Any reviewer can inspect the decoded `4,510` `graph6` lines and verify the SHA-256 directly without executing the verifier:

```bash
python3 -I -S -B -c '
import ast, base64, hashlib, lzma
tree = ast.parse(open("verifiers/ufin_01_codex_core_verify.py").read())
fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "census_sales_through_42")
enc = next(ast.literal_eval(s.value) for s in fn.body if isinstance(s, ast.Assign) and s.targets[0].id == "encoded")
raw = lzma.decompress(base64.b32decode(enc))
lines = raw.decode("ascii").splitlines()
print("sha256:", hashlib.sha256(raw).hexdigest())
print("count:", len(lines), "first 5:", lines[:5])
'
```
