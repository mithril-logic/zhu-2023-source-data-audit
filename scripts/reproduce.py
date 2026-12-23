#!/usr/bin/env python3
"""
Reproducible source-data audit of two 2023 papers co-authored by Wei-Guo Zhu.

  * Zhang et al., Nat Struct Mol Biol (2023), doi:10.1038/s41594-023-01107-3
  * Shu et al.,   Nat Commun        (2023), doi:10.1038/s41467-023-42508-8

Usage (from the repository root):
    python3 scripts/reproduce.py            # verify checksums, recompute every reported number
    python3 scripts/reproduce.py --figures  # also regenerate the three evidence figures

Exit status is 0 only if every check passes. Requires: openpyxl (and matplotlib for --figures).
Author: lordmaster (mithril-logic)
"""
import hashlib
import os
import sys
from collections import Counter

import openpyxl
from openpyxl.utils import get_column_letter as L

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
FIGS = os.path.join(ROOT, "figures")

FAILURES = []
N_CHECKS = 0


def check(label, condition, detail=""):
    global N_CHECKS
    N_CHECKS += 1
    status = "PASS" if condition else "FAIL"
    if not condition:
        FAILURES.append(label)
    print(f"  [{status}] {label}" + (f"  -> {detail}" if detail else ""))


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sheet(rel, name):
    return openpyxl.load_workbook(os.path.join(DATA, rel), data_only=True)[name]


def col_rows(ws, letter, r0, r1):
    """Values of one column for spreadsheet rows r0..r1 inclusive (None kept, keeps row alignment)."""
    c = openpyxl.utils.column_index_from_string(letter)
    return [ws.cell(r, c).value for r in range(r0, r1 + 1)]


def paired(a, b):
    return [(x, y) for x, y in zip(a, b) if is_num(x) and is_num(y)]


def ratio_stats(src, dst):
    """Point-by-point dst/src over rows where both are numeric. Returns (n, median k, max rel err)."""
    p = paired(src, dst)
    rs = sorted(y / x for x, y in p if x != 0)
    k = rs[len(rs) // 2]
    return len(p), k, max(abs(r / k - 1) for r in rs)


def max_abs_diff(a, b):
    p = paired(a, b)
    return len(p), max(abs(x - y) for x, y in p)


# ----------------------------------------------------------------------------------------------
# 0. Checksums
# ----------------------------------------------------------------------------------------------
def check_hashes():
    print("\n== 0. SHA-256 integrity of the bundled source-data files ==")
    manifest = os.path.join(DATA, "SHA256SUMS")
    bad = 0
    n = 0
    with open(manifest) as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            digest, rel = line.split(None, 1)
            n += 1
            if sha256(os.path.join(DATA, rel.strip())) != digest:
                bad += 1
                print("    mismatch:", rel)
    check(f"{n} bundled files match data/SHA256SUMS", bad == 0 and n == 19, f"{n} files, {bad} mismatches")


# ----------------------------------------------------------------------------------------------
# 1. NSMB 2023: scaled replicates within laser micro-irradiation time courses
# ----------------------------------------------------------------------------------------------
def scaled_pair(rel, sh, src_col, dst_col, k_expected, label):
    ws = sheet(rel, sh)
    src = col_rows(ws, src_col, 3, 63)   # row 3 = t0 (normalised to 100), rows 4..63 = 60 post-irradiation points
    dst = col_rows(ws, dst_col, 3, 63)
    n, k, mre = ratio_stats(src[1:], dst[1:])
    ok = n == 60 and abs(k / k_expected - 1) < 1e-6 and mre < 1e-6
    t0 = (src[0], dst[0])
    check(label, ok, f"n={n}, ratio={k:.6f}, max_rel_err={mre:.2e}, t0={t0}")
    return k, mre


def nsmb_scaled_replicates():
    print("\n== 1. NSMB 2023: replicates that are exact scalar multiples of other replicates (60 post-irradiation points) ==")
    print("  -- Extended Data Fig. 7d (MOESM30.xlsx, sheet '7d', group WT): R2,R3,R4,R5,R6,R9,R11,R12 are one scaled family")
    scaled_pair("nsmb2023/MOESM30.xlsx", "7d", "D", "E", 1.10, "7d WT: R3 (E) = 1.100000 x R2 (D)")
    scaled_pair("nsmb2023/MOESM30.xlsx", "7d", "E", "F", 1 / 1.4, "7d WT: R4 (F) = R3 (E) / 1.400000")
    scaled_pair("nsmb2023/MOESM30.xlsx", "7d", "E", "G", 1 / 1.3, "7d WT: R5 (G) = R3 (E) / 1.300000")
    scaled_pair("nsmb2023/MOESM30.xlsx", "7d", "E", "H", 1.01, "7d WT: R6 (H) = 1.010000 x R3 (E)")
    scaled_pair("nsmb2023/MOESM30.xlsx", "7d", "D", "K", 1 / 0.89, "7d WT: R9 (K) = R2 (D) / 0.890000")
    scaled_pair("nsmb2023/MOESM30.xlsx", "7d", "D", "M", 12 / 13, "7d WT: R11 (M) = 0.923077 x R2 (D)  (= 12/13)")
    scaled_pair("nsmb2023/MOESM30.xlsx", "7d", "D", "N", 0.977073, "7d WT: R12 (N) = 0.977073 x R2 (D)")
    scaled_pair("nsmb2023/MOESM30.xlsx", "7d", "P", "Q", 1 / 1.24, "7d WT: R15 (Q) = R14 (P) / 1.240000")

    print("  -- Extended Data Fig. 7a RPA70 (MOESM30.xlsx, sheet '7a RPA70')")
    ws = sheet("nsmb2023/MOESM30.xlsx", "7a RPA70")
    worst = 0.0
    all_ok = True
    for i in range(7):
        s = L(openpyxl.utils.column_index_from_string("AP") + i)
        d = L(openpyxl.utils.column_index_from_string("BC") + i)
        src = col_rows(ws, s, 3, 63)[1:]
        dst = col_rows(ws, d, 3, 63)[1:]
        n, k, mre = ratio_stats(src, dst)
        worst = max(worst, mre)
        all_ok &= n == 60 and abs(k / 1.12 - 1) < 1e-6 and mre < 1e-6
        print(f"      H113/121A R{14+i} ({d}) / R{1+i} ({s}): n={n}, ratio={k:.6f}, max_rel_err={mre:.2e}")
    check("7a RPA70 H113/121A: R14-R20 (BC-BI) = 1.120000 x R1-R7 (AP-AV), 7 pairs x 60 = 420 values",
          all_ok, f"worst max_rel_err={worst:.2e}")
    scaled_pair("nsmb2023/MOESM30.xlsx", "7a RPA70", "E", "O", 1.15, "7a RPA70 WT: R14 (O) = 1.150000 x R4 (E)")

    print("  -- Extended Data Fig. 6f (MOESM28.xlsx)")
    ws = sheet("nsmb2023/MOESM28.xlsx", "6f RPA70")
    worst = 0.0
    all_ok = True
    for i in range(6):
        s = L(openpyxl.utils.column_index_from_string("F") + i)
        d = L(openpyxl.utils.column_index_from_string("L") + i)
        n, k, mre = ratio_stats(col_rows(ws, s, 3, 63)[1:], col_rows(ws, d, 3, 63)[1:])
        worst = max(worst, mre)
        all_ok &= n == 60 and abs(k - 1 / 1.02) < 1e-6 and mre < 1e-6
        print(f"      RPA70 WT R{10+i} ({d}) / R{4+i} ({s}): n={n}, ratio={k:.6f} (= 1/1.02), max_rel_err={mre:.2e}")
    check("6f RPA70 WT: R10-R15 (L-Q) = R4-R9 (F-K) / 1.020000, 6 pairs x 60 = 360 values",
          all_ok, f"worst max_rel_err={worst:.2e}")
    scaled_pair("nsmb2023/MOESM28.xlsx", "6f RPA70", "D", "K", 1.15, "6f RPA70 WT: R9 (K) = 1.150000 x R2 (D)")
    scaled_pair("nsmb2023/MOESM28.xlsx", "6f 53BP1", "D", "S", 1.12, "6f 53BP1 WT: R17 (S) = 1.120000 x R2 (D)")

    print("  -- Extended Data Fig. 3i (MOESM23.xlsx, sheet '3i', group DMSO)")
    scaled_pair("nsmb2023/MOESM23.xlsx", "3i", "D", "L", 1.12, "3i DMSO: R10 (L) = 1.120000 x R2 (D)")
    scaled_pair("nsmb2023/MOESM23.xlsx", "3i", "J", "M", 1 / 1.1, "3i DMSO: R11 (M) = R8 (J) / 1.100000")


# ----------------------------------------------------------------------------------------------
# 2. NSMB 2023: cross-figure / cross-cell-line recycling
# ----------------------------------------------------------------------------------------------
def replicate_columns(rel, sh):
    """Return list of (letter, group, replicate label, values rows 3..63) for columns labelled R<number>."""
    ws = sheet(rel, sh)
    out = []
    grp = ""
    for c in range(1, ws.max_column + 1):
        g = ws.cell(1, c).value
        if g is not None and str(g).strip():
            grp = str(g).strip()
        lab = ws.cell(2, c).value
        vals = [ws.cell(r, c).value for r in range(3, 64)]
        if isinstance(lab, str) and lab.strip().startswith("R") and sum(is_num(v) for v in vals) >= 50:
            out.append((L(c), grp, lab.strip(), vals))
    return out


def nsmb_recycling():
    print("\n== 2. NSMB 2023: curves reused across figures, assays and cell lines ==")
    f4 = [c for c in replicate_columns("nsmb2023/MOESM12.xlsx", "Sheet1") if c[1] == "WT"]
    pyr = [c for c in replicate_columns("nsmb2023/MOESM21.xlsx", "2a") if c[1] == "Pyruvate sensor"]
    shnc = [c for c in replicate_columns("nsmb2023/MOESM23.xlsx", "3h") if c[1] == "shNC"]
    f1j = replicate_columns("nsmb2023/MOESM6.xlsx", "1j")
    hct = [c for c in f1j if c[1] == "HCT116"]
    hela = [c for c in f1j if c[1] == "HeLa"]
    print(f"  columns: Fig. 4 WT={len(f4)}, ED Fig. 2a Pyruvate sensor={len(pyr)}, ED Fig. 3h shNC={len(shnc)}, "
          f"Fig. 1j HCT116={len(hct)}, Fig. 1j HeLa={len(hela)}")

    # 2a. ED Fig. 2a 'Pyruvate sensor' vs Fig. 4 'WT' (post-t0 points, row-aligned)
    matched = []
    worst = 0.0
    for p in pyr:
        for f in f4:
            n, k, mre = ratio_stats(f[3][1:], p[3][1:])
            if n >= 50 and abs(k / 2.5 - 1) < 1e-6 and mre < 1e-6:
                matched.append((p, f))
                worst = max(worst, mre)
    check("ED Fig. 2a 'Pyruvate sensor': all 20 curves = 2.500000 x a Fig. 4 'WT' curve (60 post-t0 points each)",
          len(pyr) == 20 and len({m[0][0] for m in matched}) == 20, f"{len({m[0][0] for m in matched})}/20 matched, worst max_rel_err={worst:.2e}")
    src_labels = Counter()
    for p, f in matched:
        idx = int(f[2][1:])
        src_labels["Fig4 WT R1-R20 (= ED Fig 3h shNC)" if idx <= 20 else
                   "Fig4 WT R21-R32 (= Fig 1j HCT116)" if idx <= 32 else "Fig4 WT R33-R47 (= Fig 1j HeLa)"] += 1
    for p, f in matched:
        print(f"      2a Pyruvate {p[2]} ({p[0]}) = 2.5 x Fig. 4 WT {f[2]} ({f[0]})")
    print("      origin of the matched Fig. 4 WT curves:", dict(src_labels))
    check("of the 20 matched Fig. 4 WT curves, 16 are R1-R20 (ED Fig. 3h shNC copies) and 4 are R21-R32 (Fig. 1j HCT116 copies)",
          src_labels["Fig4 WT R1-R20 (= ED Fig 3h shNC)"] == 16 and src_labels["Fig4 WT R21-R32 (= Fig 1j HCT116)"] == 4)

    # 2b. Fig. 4 WT R1-R47 stitched from three other groups
    def exact_to(target_cols, source_cols):
        hits = []
        for t in target_cols:
            for s in source_cols:
                n, d = max_abs_diff(t[3], s[3])
                if n == 61 and d == 0.0:
                    hits.append((t, s))
        return hits
    h_shnc = exact_to(f4[0:20], shnc)
    h_hct = exact_to(f4[20:32], hct)
    h_hela = exact_to(f4[32:47], hela)
    total_vals = sum(sum(is_num(v) for v in c[3]) for c in f4)
    check("Fig. 4 (MOESM12) WT has 47 replicate columns", len(f4) == 47, f"{len(f4)}")
    check("Fig. 4 WT R1-R20 == ED Fig. 3h shNC R1-R20 (identical, all 61 rows)",
          len({h[0][0] for h in h_shnc}) == 20 and all(h[0][2] == h[1][2] for h in h_shnc))
    check("Fig. 4 WT R21-R32 == Fig. 1j HCT116 R1-R12 (identical, all 61 rows)",
          len({h[0][0] for h in h_hct}) == 12)
    check("Fig. 4 WT R33-R47 == Fig. 1j HeLa R1-R15 (identical, all 61 rows)",
          len({h[0][0] for h in h_hela}) == 15)
    print(f"      total numeric values in Fig. 4 WT R1-R47: {total_vals}")
    check("Fig. 4 WT R1-R47 contain 2,867 numeric values (20x61 + 12x61 + 15x61)", total_vals == 2867, str(total_vals))

    # 2c. Fig. 5f WT = 1.16 x ED Fig. 2g WT
    ws5 = sheet("nsmb2023/MOESM14.xlsx", "5f")
    ws2g = sheet("nsmb2023/MOESM21.xlsx", "2g")
    a = [ws5.cell(r, 5).value for r in range(3, ws5.max_row + 1) if is_num(ws5.cell(r, 5).value)]
    b = [ws2g.cell(r, 2).value for r in range(2, ws2g.max_row + 1) if is_num(ws2g.cell(r, 2).value)]
    rs = [x / y for x, y in zip(a, b)]
    print(f"      Fig. 5f WT / ED Fig. 2g WT: n={len(rs)}, min={min(rs):.8f}, max={max(rs):.8f}, mean={sum(rs)/len(rs):.8f}")
    check("Fig. 5f WT (MOESM14, n=78) = 1.160000 x ED Fig. 2g WT (MOESM21, n=78), cell by cell",
          len(a) == 78 and len(b) == 78 and max(abs(r / 1.16 - 1) for r in rs) < 1e-6,
          f"max_rel_err={max(abs(r / 1.16 - 1) for r in rs):.2e}")

    # 2d. ED Fig. 3h: identical curve in two different shRNA groups
    ws = sheet("nsmb2023/MOESM23.xlsx", "3h")
    n, d = max_abs_diff(col_rows(ws, "Y", 3, 63), col_rows(ws, "AI", 3, 63))
    check("ED Fig. 3h: shPARP1#1 R3 (Y) == shPARP1#2 R1 (AI), identical across all 61 rows", n == 61 and d == 0.0,
          f"n={n}, max_abs_diff={d}")


# ----------------------------------------------------------------------------------------------
# 3. NSMB 2023: duplicated blocks in Fig. 6d
# ----------------------------------------------------------------------------------------------
def fig6d_blocks():
    print("\n== 3. NSMB 2023: duplicated values and repeated contiguous blocks in Fig. 6d (MOESM16.xlsx, sheet '6d') ==")
    ws = sheet("nsmb2023/MOESM16.xlsx", "6d")
    stats = {}
    grp = ""
    for c in range(1, ws.max_column + 1):
        g = ws.cell(1, c).value
        if g is not None and str(g).strip():
            grp = str(g).strip()
        sub = ws.cell(2, c).value
        vals = [ws.cell(r, c).value for r in range(3, ws.max_row + 1) if is_num(ws.cell(r, c).value)]
        if len(vals) >= 20:
            dup = len(vals) - len(set(vals))
            stats[L(c)] = (grp, str(sub).strip(), len(vals), len(set(vals)), dup)
            print(f"      col {L(c)} [{grp} / {str(sub).strip()}]: n={len(vals)}, unique={len(set(vals))}, "
                  f"duplicated={dup} ({100*dup/len(vals):.1f}%)")
    expected = {"B": (585, 360), "D": (249, 150), "E": (548, 376), "L": (321, 225),
                "N": (727, 381), "J": (514, 389), "M": (356, 280), "R": (252, 252), "S": (274, 273)}
    for c, (n, u) in expected.items():
        check(f"6d col {c} [{stats[c][0]} / {stats[c][1]}]: n={n}, unique={u}", stats[c][2] == n and stats[c][3] == u)

    def block(c, r0, r1):
        return [ws.cell(r, c).value for r in range(r0, r1 + 1)]
    copies = [(39, 72), (97, 130), (131, 164), (189, 222), (224, 257)]
    base = block(2, 3, 36)
    ok = all(block(2, a, b) == base for a, b in copies)
    check("6d col B [NO IR / WT]: the 34-row block in rows 3-36 is repeated verbatim at rows 39-72, 97-130, 131-164, 189-222, 224-257", ok)
    extra = block(2, 335, 368) == base
    print(f"      (additional verbatim copy of the same 34-row block at rows 335-368: {extra})")
    check("6d col D [NO IR / H2A]: 14-row block rows 3-16 repeated verbatim at rows 23-36, 43-56, 65-78, 99-112",
          all(block(4, a, a + 13) == block(4, 3, 16) for a in (23, 43, 65, 99)))
    check("6d col M [IR-2 h / C2A]: rows 21-50 == rows 60-89 (30 rows) and rows 212-236 == rows 322-346 (25 rows)",
          block(13, 21, 50) == block(13, 60, 89) and block(13, 212, 236) == block(13, 322, 346))

    ws4 = sheet("nsmb2023/MOESM12.xlsx", "Sheet1")
    c = openpyxl.utils.column_index_from_string("BW")
    check("Fig. 4 (MOESM12) col BW [4A / R4]: rows 32-38 == rows 55-61 (7 rows)",
          [ws4.cell(r, c).value for r in range(32, 39)] == [ws4.cell(r, c).value for r in range(55, 62)])


# ----------------------------------------------------------------------------------------------
# 4. Nature Communications 2023: Supplementary Data file 2
# ----------------------------------------------------------------------------------------------
def natcommun():
    print("\n== 4. Nat Commun 2023: Supplementary Data file 2 (MOESM3.xlsx) ==")
    ws = sheet("natcommun2023/MOESM3.xlsx", "Supplementary Data file 2")
    hdr = [ws.cell(1, c).value for c in range(2, 12)]
    print("      header:", hdr)
    rows = {r: (ws.cell(r, 2).value, [ws.cell(r, c).value for c in range(3, 12)]) for r in range(2, 62)}
    check("Supplementary Data file 2 contains 60 genes (rows 2-61)", len(rows) == 60 and all(v[0] for v in rows.values()))
    n_formula = sum(1 for row in ws.iter_rows() for cell in row if isinstance(cell.value, str) and cell.value.startswith("="))
    check("no Excel formulas in Supplementary Data file 2 (all values hard-coded)", n_formula == 0, f"{n_formula} formulas")

    blockA = list(range(28, 41))   # last 13 of 39 iCAF markers
    blockB = list(range(52, 62))   # last 10 of 21 myCAF markers
    blk = blockA + blockB
    check("Block A rows 28-40 are the last 13 iCAF markers and rows 41-61 are myCAF markers",
          ws.cell(2, 1).value == "iCAFs markers" and ws.cell(41, 1).value == "myCAFs markers",
          f"A2={ws.cell(2,1).value!r}, A41={ws.cell(41,1).value!r}")

    def rel(r, i_t, i_c, k):
        v = rows[r][1]
        return abs((v[i_t] / v[i_c]) / k - 1)

    r3_05 = [r for r in blk if rel(r, 5, 2, 9 / 8) < 5e-3]
    r3_6 = [r for r in blk if rel(r, 5, 2, 9 / 8) < 5e-6]
    r1_05 = [r for r in blk if rel(r, 3, 0, 11 / 12) < 5e-3]
    r1_6 = [r for r in blk if rel(r, 3, 0, 11 / 12) < 5e-6]
    print("      row gene        14837T-CM-1/CAFs-1   14837T-CM-3/CAFs-3   14837T-CM-2 vs CAFs-2")
    for r in blk:
        g, v = rows[r]
        same = "identical" if v[4] == v[1] else f"{v[1]!r} -> {v[4]!r}"
        print(f"      {r:>3} {g:<11} {v[3]/v[0]:.7f}          {v[5]/v[2]:.7f}          {same}")
    check("Replicate 3: 14837T-CM-3 / CAFs-3 = 9/8 within 0.5% for 23/23 genes in blocks A+B", len(r3_05) == 23, f"{len(r3_05)}/23")
    check("Replicate 3: 14/23 genes match 9/8 to relative error < 5e-6", len(r3_6) == 14, f"{len(r3_6)}/23")
    check("Replicate 1: 14837T-CM-1 / CAFs-1 = 11/12 within 0.5% for 20/23 genes (all of rows 30-40 and 53-61)",
          len(r1_05) == 20 and set(r1_05) == set(range(30, 41)) | set(range(53, 62)), f"{len(r1_05)}/23")
    check("Replicate 1: 11/23 genes match 11/12 to relative error < 5e-6", len(r1_6) == 11, f"{len(r1_6)}/23")
    outside = [r for r in rows if r not in blk and (rel(r, 5, 2, 9 / 8) < 5e-3 or rel(r, 3, 0, 11 / 12) < 5e-3)]
    check("no gene outside blocks A+B shows the 9/8 or 11/12 ratio (within 0.5%)", not outside, f"outside hits: {outside}")

    identical = [r for r in blk if rows[r][1][4] == rows[r][1][1]]
    edited = [r for r in blk if rows[r][1][4] != rows[r][1][1]]
    check("Replicate 2: 14837T-CM-2 identical to CAFs-2 for 15/23 genes in blocks A+B", len(identical) == 15,
          ", ".join(rows[r][0] for r in identical))
    expected_edits = {30: (0.000192881, 0.000193881), 33: (0.000886249, 0.000986249), 34: (0.000342882, 0.000142882),
                      36: (0.000258061, 0.000158061), 39: (0.003150944, 0.003650944), 55: (0.0000112, 0.0000132),
                      59: (0.0000174, 0.00000741), 61: (0.0000301, 0.0000101)}
    got = {r: (rows[r][1][1], rows[r][1][4]) for r in edited}
    check("Replicate 2: the other 8/23 genes differ from CAFs-2 by the listed edits", len(edited) == 8 and got == expected_edits,
          "; ".join(f"R{r} {rows[r][0]}: {a!r} -> {b!r}" for r, (a, b) in sorted(got.items())))

    all_r = list(rows)
    m_c = sum(rows[r][1][0] > rows[r][1][1] > rows[r][1][2] for r in all_r)
    m_t = sum(rows[r][1][3] > rows[r][1][4] > rows[r][1][5] for r in all_r)
    m_s = sum(rows[r][1][6] < rows[r][1][7] < rows[r][1][8] for r in all_r)
    check("(secondary) CAFs-1 > CAFs-2 > CAFs-3 for 60/60 genes", m_c == 60, f"{m_c}/60")
    check("(secondary) 14837T-CM-1 > -2 > -3 for 54/60 genes", m_t == 54, f"{m_t}/60")
    check("(secondary) 15376T-CM-1 < -2 < -3 for 43/60 genes", m_s == 43, f"{m_s}/60")
    rep = [rows[r][0] for r in all_r if abs(rows[r][1][8] / rows[r][1][2] - 2.9354099) < 1e-6]
    check("(secondary) 15376T-CM-3 / CAFs-3 = 2.9354099 for 6 genes (Ly6a, Gstm1, Apoe, Adm, Clec3b, Spp1)",
          rep == ["Ly6a", "Gstm1", "Apoe", "Adm", "Clec3b", "Spp1"], ", ".join(rep))


# ----------------------------------------------------------------------------------------------
# Figures
# ----------------------------------------------------------------------------------------------
def make_figures():
    import numpy as np
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    t = np.arange(0, 610, 10)

    def series(rel, sh, letter):
        return np.array([np.nan if not is_num(v) else float(v) for v in col_rows(sheet(rel, sh), letter, 3, 63)])

    # Figure 1
    fig, axes = plt.subplots(1, 3, figsize=(16, 4.8), dpi=160)
    ax = axes[0]
    for letter, lab in [("D", "R2 (D)"), ("E", "R3 (E) = 1.10x"), ("F", "R4 (F) = 0.786x"), ("G", "R5 (G) = 0.846x"),
                        ("H", "R6 (H) = 1.111x"), ("K", "R9 (K) = 1.124x"), ("M", "R11 (M) = 0.923x"), ("N", "R12 (N) = 0.977x")]:
        ax.plot(t, series("nsmb2023/MOESM30.xlsx", "7d", letter), lw=1.2, label=lab)
    ax.set_title("A. ED Fig. 7d (MOESM30): 8 'WT' replicates\nare exact scalar multiples of R2 (t>=10s)", fontsize=10, fontweight="bold")
    ax.set_xlabel("Time (s)"); ax.set_ylabel("Fluorescence intensity")
    ax.legend(fontsize=7.2, loc="upper right"); ax.grid(alpha=0.25)

    ax = axes[1]
    for i in range(7):
        s = series("nsmb2023/MOESM30.xlsx", "7a RPA70", L(42 + i))
        d = series("nsmb2023/MOESM30.xlsx", "7a RPA70", L(55 + i))
        ax.plot(t[1:], d[1:] / s[1:], lw=1.3, label=f"R{14+i}/R{1+i}")
    ax.axhline(1.12, color="black", ls="--", lw=1.0, alpha=0.7); ax.set_ylim(1.115, 1.125)
    ax.set_title("B. ED Fig. 7a RPA70 (MOESM30): H113/121A\nR14-R20 / R1-R7 == 1.120000 (all 60 pts)", fontsize=10, fontweight="bold")
    ax.set_xlabel("Time (s)"); ax.set_ylabel("Point-by-point ratio")
    ax.legend(fontsize=7.5, loc="upper right", ncol=2); ax.grid(alpha=0.25)

    ax = axes[2]
    for p, f, lab in [("C", "C", "2a R1 / F4 R1"), ("D", "D", "2a R2 / F4 R2"), ("F", "F", "2a R4 / F4 R4"),
                      ("J", "J", "2a R8 / F4 R8"), ("P", "P", "2a R14 / F4 R14"), ("V", "Z", "2a R20 / F4 R24")]:
        a = series("nsmb2023/MOESM21.xlsx", "2a", p)
        b = series("nsmb2023/MOESM12.xlsx", "Sheet1", f)
        ax.plot(t[1:], a[1:] / b[1:], lw=1.3, label=lab)   # row-aligned (2a R1 has an empty t0 cell)
    ax.axhline(2.50, color="black", ls="--", lw=1.0, alpha=0.7); ax.set_ylim(2.495, 2.505)
    ax.set_title("C. ED Fig. 2a 'Pyruvate sensor' / Fig. 4 'WT'\n20/20 curves == 2.500000x (all 60 pts)", fontsize=10, fontweight="bold")
    ax.set_xlabel("Time (s)"); ax.set_ylabel("Point-by-point ratio")
    ax.legend(fontsize=7.5, loc="upper right"); ax.grid(alpha=0.25)
    plt.tight_layout()
    plt.savefig(os.path.join(FIGS, "evidence_1_scaled_replicates.png")); plt.close()

    # Figure 2
    ws5 = sheet("nsmb2023/MOESM14.xlsx", "5f"); ws2g = sheet("nsmb2023/MOESM21.xlsx", "2g")
    a = np.array([ws5.cell(r, 5).value for r in range(3, ws5.max_row + 1) if is_num(ws5.cell(r, 5).value)])
    b = np.array([ws2g.cell(r, 2).value for r in range(2, ws2g.max_row + 1) if is_num(ws2g.cell(r, 2).value)])
    ws6 = sheet("nsmb2023/MOESM16.xlsx", "6d")
    colb = np.array([ws6.cell(r, 2).value for r in range(3, 258) if is_num(ws6.cell(r, 2).value)])
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8), dpi=160)
    ax = axes[0]
    ax.scatter(b, a, s=22, alpha=0.85, color="#1f77b4", label="78 paired cells")
    xs = np.linspace(b.min(), b.max(), 100)
    ax.plot(xs, 1.16 * xs, "r--", lw=1.4, label="Exact y = 1.16 x (max rel err 2.59e-7)")
    ax.set_title("A. Fig. 5f 'WT' vs ED Fig. 2g 'WT' (n=78)\nExact 1.160000x scaling across all 78 cells", fontsize=10, fontweight="bold")
    ax.set_xlabel("ED Fig. 2g WT (MOESM21)"); ax.set_ylabel("Fig. 5f WT (MOESM14)")
    ax.legend(fontsize=8.5); ax.grid(alpha=0.25)
    ax = axes[1]
    x34 = np.arange(1, 35)
    ax.plot(x34, colb[0:34], "o-", lw=2.2, ms=4, label="Rows 3-36")
    ax.plot(x34, colb[36:70] + 0.15, "s--", lw=1.3, ms=3, label="Rows 39-72 (+0.15 offset)")
    ax.plot(x34, colb[94:128] + 0.30, "^:", lw=1.3, ms=3, label="Rows 97-130 (+0.30 offset)")
    ax.plot(x34, colb[128:162] + 0.45, "d-.", lw=1.3, ms=3, label="Rows 131-164 (+0.45 offset)")
    ax.set_title("B. Fig. 6d 'NO IR / WT' (MOESM16): Same 34-cell\nblock pasted repeatedly (offsets for visibility)", fontsize=10, fontweight="bold")
    ax.set_xlabel("Position within 34-row block"); ax.set_ylabel("Reported value (+ vertical offset)")
    ax.legend(fontsize=8); ax.grid(alpha=0.25)
    plt.tight_layout()
    plt.savefig(os.path.join(FIGS, "evidence_2_fig5f_and_fig6d.png")); plt.close()

    # Figure 3
    ws = sheet("natcommun2023/MOESM3.xlsx", "Supplementary Data file 2")
    vals = np.array([[float(ws.cell(r, c).value) for c in range(3, 12)] for r in range(2, 62)])
    rn = np.arange(2, 62)
    fig = plt.figure(figsize=(13, 9.5), dpi=160)
    gs = fig.add_gridspec(3, 1, height_ratios=[1, 1, 1.35], hspace=0.42)
    ax1 = fig.add_subplot(gs[0])
    ax1.axvspan(27.5, 40.5, color="#ffe0e0", alpha=0.6, label="Block A: iCAF markers R28-R40 (13 genes)")
    ax1.axvspan(51.5, 61.5, color="#ffe0b2", alpha=0.6, label="Block B: myCAF markers R52-R61 (10 genes)")
    ax1.axhline(11 / 12, color="#b71c1c", ls="--", lw=1.3, label="Exact 11/12 = 0.916667")
    ax1.plot(rn, vals[:, 3] / vals[:, 0], "o-", ms=4, lw=0.8, color="#1565c0")
    ax1.set_ylim(0.5, 2.2); ax1.set_xlim(1, 62); ax1.set_ylabel("Ratio: 14837T-CM-1 / CAFs-1")
    ax1.set_title("A. Replicate 1 ratio (14837T-CM-1 / CAFs-1): flat at 11/12 for 20/23 genes in Blocks A+B (11/11 in R30-R40, 9/9 in R53-R61)", fontsize=10, fontweight="bold")
    ax1.legend(loc="upper left", fontsize=8, ncol=3); ax1.grid(alpha=0.25)
    ax2 = fig.add_subplot(gs[1])
    ax2.axvspan(27.5, 40.5, color="#ffe0e0", alpha=0.6); ax2.axvspan(51.5, 61.5, color="#ffe0b2", alpha=0.6)
    ax2.axhline(9 / 8, color="#b71c1c", ls="--", lw=1.3, label="Exact 9/8 = 1.125000")
    ax2.plot(rn, vals[:, 5] / vals[:, 2], "o-", ms=4, lw=0.8, color="#2e7d32")
    ax2.set_ylim(0.4, 2.2); ax2.set_xlim(1, 62)
    ax2.set_xlabel("Spreadsheet row in Supplementary Data file 2 (R2-R40: iCAF markers; R41-R61: myCAF markers)")
    ax2.set_ylabel("Ratio: 14837T-CM-3 / CAFs-3")
    ax2.set_title("B. Replicate 3 ratio (14837T-CM-3 / CAFs-3): flat at 9/8 across all 23/23 genes in Blocks A+B", fontsize=10, fontweight="bold")
    ax2.legend(loc="upper left", fontsize=8); ax2.grid(alpha=0.25)
    ax3 = fig.add_subplot(gs[2]); ax3.axis("off")
    ax3.set_title("C. Replicate 2 (CAFs-2 vs 14837T-CM-2) in Blocks A+B: 15/23 identical copies + 8/23 single-digit edits", fontsize=10, fontweight="bold", pad=6)
    table_rows = [
        ["Row / Gene", "CAFs-2", "14837T-CM-2", "Edit", "Row / Gene", "CAFs-2", "14837T-CM-2", "Edit"],
        ["R30 Dpt", "0.000192881", "0.000193881", "2 -> 3", "R28 Ptx3", "0.000175043", "0.000175043", "identical"],
        ["R33 Ogn", "0.000886249", "0.000986249", "8 -> 9", "R29 Tnfaip6", "0.000284359", "0.000284359", "identical"],
        ["R34 Col14a1", "0.000342882", "0.000142882", "3 -> 1", "R31 Plpp3", "0.015409886", "0.015409886", "identical"],
        ["R36 Adamts5", "0.000258061", "0.000158061", "2 -> 1", "R32 Cxcl12", "0.0000513", "0.0000513", "identical"],
        ["R39 Sfrp2", "0.003150944", "0.003650944", "1 -> 6", "R35 Svep1", "0.000135445", "0.000135445", "identical"],
        ["R55 Cthrc1", "0.0000112", "0.0000132", "1 -> 3", "R37 Dpep1", "0.000224655", "0.000224655", "identical"],
        ["R59 Col12a1", "0.0000174", "0.00000741", "drop '1'", "R38 Htra3", "0.000147193", "0.000147193", "identical"],
        ["R61 H19", "0.0000301", "0.0000101", "3 -> 1", "R40 Scara5", "0.001068646", "0.001068646", "identical"],
    ]
    tbl = ax3.table(cellText=table_rows, loc="center", cellLoc="center")
    tbl.auto_set_font_size(False); tbl.set_fontsize(8); tbl.scale(1.0, 1.35)
    for (ri, ci), cell in tbl.get_celld().items():
        if ri == 0:
            cell.set_facecolor("#263238"); cell.set_text_props(color="white", fontweight="bold")
        elif ci == 3 and ri >= 1:
            cell.set_facecolor("#ffcdd2"); cell.set_text_props(fontweight="bold", color="#b71c1c")
        elif ci == 7 and ri >= 1:
            cell.set_facecolor("#fff9c4"); cell.set_text_props(fontweight="bold")
    fig.suptitle("Nature Communications (2023) 10.1038/s41467-023-42508-8 - MOESM3.xlsx (Supplementary Data file 2)\n"
                 "Exact rational scaling (11/12 and 9/8), identical copies, and single-digit edits in 14837T-CM vs CAFs",
                 fontsize=11, fontweight="bold", y=0.98)
    plt.savefig(os.path.join(FIGS, "evidence_natcommun2023_sd2.png"), bbox_inches="tight"); plt.close()
    print("\nRegenerated figures in figures/")


def main():
    check_hashes()
    nsmb_scaled_replicates()
    nsmb_recycling()
    fig6d_blocks()
    natcommun()
    if "--figures" in sys.argv:
        make_figures()
    print(f"\n==== {N_CHECKS - len(FAILURES)}/{N_CHECKS} checks passed ====")
    if FAILURES:
        print("FAILED:", *FAILURES, sep="\n  ")
        return 1
    print("All checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
