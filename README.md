# Source-data audit of two 2023 papers co-authored by Wei-Guo Zhu

**Author:** lordmaster (mithril-logic)

This repository documents numerical anomalies in the publisher-hosted source data of two 2023 papers that share senior author Wei-Guo Zhu. Every number below is computed directly from the unmodified spreadsheets bundled in [`data/`](data/), and every claim is re-checked by [`scripts/reproduce.py`](scripts/reproduce.py). The observations describe the published data; they do not attribute intent to any individual.

## Papers

1. **Zhang et al., *Nature Structural & Molecular Biology* (2023).** "PARylated PDHE1α generates acetyl-CoA for local chromatin acetylation and DNA damage repair."
   Jun Zhang, Feng Chen, Yuan Tian, Wenchao Xu, Qian Zhu, Zhenhai Li, Lingyu Qiu, Xiaopeng Lu, Bin Peng, Xiangyu Liu, Haiyun Gan, Baohua Liu, Xingzhi Xu & Wei-Guo Zhu.
   *Nat Struct Mol Biol*, published 21 September 2023. DOI: [10.1038/s41594-023-01107-3](https://doi.org/10.1038/s41594-023-01107-3) (PMID 37735618).
2. **Shu et al., *Nature Communications* (2023).** "The Lin28b/Wnt5a axis drives pancreas cancer through crosstalk between cancer associated fibroblasts and tumor epithelium."
   Zhaoqi Shu, Minghe Fan, Bo Tu, Zhiheng Tang, Haojie Wang, Haimeng Li, Hengchao Li, Meng Yuan, Jingru Bai, Sihan Huo, Lina Wang, Wei-Guo Zhu, Wei Wang, Xiaoyun Liu, Shaokun Shu & Ying Zhao.
   *Nat Commun*, published 28 October 2023. DOI: [10.1038/s41467-023-42508-8](https://doi.org/10.1038/s41467-023-42508-8) (PMID 37898598, PMC10613206).

## Summary

**Airtight findings.** In both papers, columns that are presented as separate replicates are exact arithmetic transforms of other columns: one curve multiplied by a constant at every time point, or one value copied verbatim (sometimes with a single digit changed). Independent measurements cannot agree to 6 or more significant figures across 60 consecutive time points, and they cannot reproduce another sample's value to 6–9 decimal places. These patterns therefore cannot be the result of honest measurement error, rounding, or normalisation.

* **NSMB 2023: scaled replicate curves.** In the laser micro-irradiation time courses, each replicate is a 61-row column: the first row (t = 0) is normalised to 100, followed by 60 post-irradiation points. In several sheets, replicate columns are exact constant multiples of other replicate columns across all 60 post-irradiation points (maximum relative deviation below 1e-6, consistent with rounding of values stored to about 5 decimals). Because t = 0 stays at 100 in both columns, the relationship is not a rescaling of a whole trace.
  * Extended Data Fig. 7d, WT: 8 of the 15 replicates (R2, R3, R4, R5, R6, R9, R11, R12) belong to one scaled family.
  * Extended Data Fig. 7a RPA70, H113/121A: replicates R14–R20 are exactly 1.120000 × R1–R7 (420 values).
  * Extended Data Fig. 6f RPA70, WT: replicates R10–R15 are exactly R4–R9 / 1.020000 (360 values).
* **NSMB 2023: curves reused across figures, assays and cell lines.**
  * All 20 "Pyruvate sensor" curves in Extended Data Fig. 2a are exactly 2.500000 × curves from the "WT" group of the Source Data Fig. 4 file.
  * All 47 "WT" replicates in the Source Data Fig. 4 file are verbatim copies of three other groups: 20 from Extended Data Fig. 3h (shNC), 12 from Fig. 1j (HCT116) and 15 from Fig. 1j (HeLa).
  * Fig. 5f WT is exactly 1.160000 × Extended Data Fig. 2g WT for all 78 cells.
* **Nat Commun 2023: treated replicates derived from the control replicates.** In `Supplementary Data file 2` (MOESM3.xlsx), across two contiguous blocks totalling 23 of the 60 genes, the "CAFs treated with 14837T-CM" replicates are derived from the "CAFs" control replicates: replicate 3 is the control × 9/8 (23/23 genes), replicate 1 is the control × 11/12 (20/23 genes), and replicate 2 is identical to the control (15/23 genes) or differs from it by a single-digit edit (8/23 genes).

**Concerns (secondary, not by themselves conclusive).** Repeated contiguous blocks of values in Fig. 6d of NSMB 2023; a curve identical between two different shRNA groups in Extended Data Fig. 3h; strict replicate ordering across all 60 genes in the Nat Commun 2023 sheet; and one ratio repeated across six genes in that sheet. These are described in the relevant sections below.

---

## Part 1. NSMB 2023 (10.1038/s41594-023-01107-3)

### 1.1 Scaled replicate curves in the laser micro-irradiation time courses

![Scaled replicates in NSMB 2023](figures/evidence_1_scaled_replicates.png)

*Figure 1. (A) Extended Data Fig. 7d, WT: eight replicate curves that are exact scalar multiples of R2 at every post-irradiation time point, while all curves start at 100 at t = 0. (B) Extended Data Fig. 7a RPA70, H113/121A: the point-by-point ratio R14/R1 … R20/R7 is flat at 1.120000. (C) Extended Data Fig. 2a "Pyruvate sensor" divided by Source Data Fig. 4 "WT": the ratio is flat at 2.500000.*

| Sheet (file) | Group | Relationship | Points | Max relative deviation |
|---|---|---|---:|---:|
| ED Fig. 7d (`MOESM30.xlsx`, `7d`) | WT | R3 (E) = 1.100000 × R2 (D) | 60 | 3.15e-10 |
| ED Fig. 7d | WT | R4 (F) = R3 (E) / 1.400000 | 60 | 6.41e-10 |
| ED Fig. 7d | WT | R5 (G) = R3 (E) / 1.300000 | 60 | 6.69e-10 |
| ED Fig. 7d | WT | R6 (H) = 1.010000 × R3 (E) | 60 | 3.44e-7 |
| ED Fig. 7d | WT | R9 (K) = R2 (D) / 0.890000 | 60 | 3.38e-7 |
| ED Fig. 7d | WT | R11 (M) = 0.923077 × R2 (D) (= 12/13) | 60 | 3.54e-7 |
| ED Fig. 7d | WT | R12 (N) = 0.977073 × R2 (D) | 60 | 4.45e-7 |
| ED Fig. 7d | WT | R15 (Q) = R14 (P) / 1.240000 | 60 | 6.75e-7 |
| ED Fig. 7a RPA70 (`MOESM30.xlsx`) | H113/121A | R14–R20 (BC–BI) = 1.120000 × R1–R7 (AP–AV), 7 pairs | 420 | ≤ 8.89e-7 |
| ED Fig. 7a RPA70 | WT | R14 (O) = 1.150000 × R4 (E) | 60 | 7.16e-7 |
| ED Fig. 6f RPA70 (`MOESM28.xlsx`) | WT | R10–R15 (L–Q) = R4–R9 (F–K) / 1.020000 (= 0.980392 ×), 6 pairs | 360 | ≤ 6.22e-7 |
| ED Fig. 6f RPA70 | WT | R9 (K) = 1.150000 × R2 (D) | 60 | 4.02e-7 |
| ED Fig. 6f 53BP1 (`MOESM28.xlsx`) | WT | R17 (S) = 1.120000 × R2 (D) | 60 | 6.39e-7 |
| ED Fig. 3i (`MOESM23.xlsx`, `3i`) | DMSO | R10 (L) = 1.120000 × R2 (D) | 60 | 4.75e-7 |
| ED Fig. 3i | DMSO | R11 (M) = R8 (J) / 1.100000 | 60 | 5.78e-7 |

In every row of this table, the t = 0 value is 100 in both columns.

The published legends describe these panels as laser micro-irradiation live-cell imaging quantified per cell (for example, Extended Data Fig. 7d: "n = 15, 16, 12 and 9 cells for WT, R302C, K313R and R378H group"; Extended Data Fig. 6f and 7a: "n = 20 cells were collected each group").

### 1.2 Curves reused across figures, assays and cell lines

| Observation | Detail |
|---|---|
| ED Fig. 2a "Pyruvate sensor" (`MOESM21.xlsx`, `2a`) vs Source Data Fig. 4 "WT" (`MOESM12.xlsx`) | All 20 of 20 curves are exactly 2.500000 × a Source Data Fig. 4 WT curve across the 60 post-t0 points (max relative deviation ≤ 4.64e-7). 16 of the matched Fig. 4 curves are WT R1–R20 (the ED Fig. 3h shNC copies); the other 4 (Fig. 4 WT R24, R27, R31, R32) are Fig. 1j HCT116 copies. |
| Source Data Fig. 4 "WT" (`MOESM12.xlsx`) | All 47 replicates (2,867 values) are identical, row for row across all 61 rows, to other groups: R1–R20 = ED Fig. 3h shNC R1–R20 (`MOESM23.xlsx`); R21–R32 = Fig. 1j HCT116 R1–R12 (`MOESM6.xlsx`); R33–R47 = Fig. 1j HeLa R1–R15 (`MOESM6.xlsx`). |
| Fig. 5f WT (`MOESM14.xlsx`, `5f`) vs ED Fig. 2g WT (`MOESM21.xlsx`, `2g`) | Cell by cell across all 78 cells, Fig. 5f / ED Fig. 2g ranges from 1.15999966 to 1.16000022 (mean 1.15999997). |
| ED Fig. 3h (`MOESM23.xlsx`, `3h`) | shPARP1#1 R3 (column Y) is identical to shPARP1#2 R1 (column AI) across all 61 rows (concern: a single duplicated curve). |

![Fig. 5f vs ED Fig. 2g, and repeated blocks in Fig. 6d](figures/evidence_2_fig5f_and_fig6d.png)

*Figure 2. (A) Fig. 5f WT plotted against Extended Data Fig. 2g WT: all 78 cells fall on the line y = 1.16x. (B) Fig. 6d, "NO IR / WT": the same 34-row block appears repeatedly (later copies are offset vertically only so they can be seen).*

### 1.3 Concern: repeated blocks of values in Fig. 6d

In sheet `6d` of the Source Data Fig. 6 file (`MOESM16.xlsx`), values are reported mostly to 5–6 decimal places. Some columns contain almost no repeated values, for example "IR-8 h / C2A" (252 of 252 unique) and "IR-8 h / H2A" (273 of 274 unique). Other columns contain many repeated values, including long contiguous blocks repeated verbatim:

| Column | Group | n | Unique | Duplicated values |
|---|---|---:|---:|---:|
| B | NO IR / WT | 585 | 360 | 225 (38.5%) |
| D | NO IR / H2A | 249 | 150 | 99 (39.8%) |
| E | NO IR / C2H2A | 548 | 376 | 172 (31.4%) |
| J | IR-0 h / C2H2A | 514 | 389 | 125 (24.3%) |
| L | IR-2 h / WT | 321 | 225 | 96 (29.9%) |
| M | IR-2 h / C2A | 356 | 280 | 76 (21.3%) |
| N | IR-2 h / H2A | 727 | 381 | 346 (47.6%) |
| R | IR-8 h / C2A | 252 | 252 | 0 (0.0%) |
| S | IR-8 h / H2A | 274 | 273 | 1 (0.4%) |

* Column B (NO IR / WT): the 34-row block in rows 3–36 is repeated verbatim at rows 39–72, 97–130, 131–164, 189–222 and 224–257, and again at rows 335–368.
* Column D (NO IR / H2A): the 14-row block in rows 3–16 is repeated verbatim at rows 23–36, 43–56, 65–78 and 99–112.
* Column M (IR-2 h / C2A): rows 21–50 = rows 60–89 (30 rows), and rows 212–236 = rows 322–346 (25 rows).
* Separately, in the Source Data Fig. 4 file (`MOESM12.xlsx`), column BW (group 4A, R4) has rows 32–38 identical to rows 55–61 (7 rows).

These blocks look like copy-paste duplication, but unlike the exact-ratio relationships above they are presented here as a concern that the authors should explain.

---

## Part 2. Nature Communications 2023 (10.1038/s41467-023-42508-8)

The file `MOESM3.xlsx` (publisher label "Supplementary Data 1-4") contains the sheet `Supplementary Data file 2`. The article cites it together with Supplementary Fig. 9a–c: "CM from Lin28b high or Lin28b low tumors did not affect the survival and subtype switch of CAFs (Supplementary Fig. 9a–c and Supplementary Data file 2)." The sheet lists 60 genes (rows 2–61): 39 iCAF markers (rows 2–40) and 21 myCAF markers (rows 41–61). It has three replicates each for `CAFs`, `CAFs treated with 14837T-CM` and `CAFs treated with 15376T-CM`. All values are hard-coded; the sheet contains no formulas.

![Nat Commun 2023 Supplementary Data file 2](figures/evidence_natcommun2023_sd2.png)

*Figure 3. (A) Replicate 1 ratio (14837T-CM-1 / CAFs-1), flat at 11/12 in the shaded blocks. (B) Replicate 3 ratio (14837T-CM-3 / CAFs-3), flat at 9/8 across all 23 genes in the shaded blocks. (C) Replicate 2: the eight genes where 14837T-CM-2 differs from CAFs-2 by a single-digit edit, next to examples of identical values. The other identical genes are R52 Serpine2, R53 Cxcl14, R54 Thy1, R56 Sfrp1, R57 Tnc, R58 Sparcl1 and R60 Thbs2.*

The affected region is two contiguous blocks: **Block A**, rows 28–40 (the last 13 iCAF markers), and **Block B**, rows 52–61 (the last 10 myCAF markers), 23 genes in total.

| Row | Gene | 14837T-CM-1 / CAFs-1 | 14837T-CM-3 / CAFs-3 | CAFs-2 | 14837T-CM-2 | Replicate 2 |
|---:|---|---:|---:|---|---|---|
| 28 | Ptx3 | 0.8741285 | 1.1249957 | 0.000175043 | 0.000175043 | identical |
| 29 | Tnfaip6 | 0.7955181 | 1.1250006 | 0.000284359 | 0.000284359 | identical |
| 30 | Dpt | 0.9166673 | 1.1250008 | 0.000192881 | 0.000193881 | 2 → 3 |
| 31 | Plpp3 | 0.9166666 | 1.1249999 | 0.015409886 | 0.015409886 | identical |
| 32 | Cxcl12 | 0.9157895 | 1.1229236 | 0.0000513 | 0.0000513 | identical |
| 33 | Ogn | 0.9166666 | 1.1250003 | 0.000886249 | 0.000986249 | 8 → 9 |
| 34 | Col14a1 | 0.9166663 | 1.1250026 | 0.000342882 | 0.000142882 | 3 → 1 |
| 35 | Svep1 | 0.9166658 | 1.1249988 | 0.000135445 | 0.000135445 | identical |
| 36 | Adamts5 | 0.9166647 | 1.1249994 | 0.000258061 | 0.000158061 | 2 → 1 |
| 37 | Dpep1 | 0.9166670 | 1.1250031 | 0.000224655 | 0.000224655 | identical |
| 38 | Htra3 | 0.9166639 | 1.1252222 | 0.000147193 | 0.000147193 | identical |
| 39 | Sfrp2 | 0.9166667 | 1.1250002 | 0.003150944 | 0.003650944 | 1 → 6 |
| 40 | Scara5 | 0.9166671 | 1.1249993 | 0.001068646 | 0.001068646 | identical |
| 52 | Serpine2 | 0.8140000 | 1.1247444 | 0.00000712 | 0.00000712 | identical |
| 53 | Cxcl14 | 0.9157754 | 1.1254980 | 0.0000619 | 0.0000619 | identical |
| 54 | Thy1 | 0.9157175 | 1.1209677 | 0.0000332 | 0.0000332 | identical |
| 55 | Cthrc1 | 0.9173127 | 1.1250000 | 0.0000112 | 0.0000132 | 1 → 3 |
| 56 | Sfrp1 | 0.9166667 | 1.1250003 | 0.000478233 | 0.000478233 | identical |
| 57 | Tnc | 0.9180000 | 1.1252610 | 0.00000673 | 0.00000673 | identical |
| 58 | Sparcl1 | 0.9127451 | 1.1236559 | 0.00000876 | 0.00000876 | identical |
| 59 | Col12a1 | 0.9170306 | 1.1229508 | 0.0000174 | 0.00000741 | leading "1" dropped |
| 60 | Thbs2 | 0.9154930 | 1.1250000 | 0.0000183 | 0.0000183 | identical |
| 61 | H19 | 0.9169083 | 1.1228814 | 0.0000301 | 0.0000101 | 3 → 1 |

Counts within the 23 genes of Blocks A and B:

| Comparison | Expected factor | Within 0.5% | Within relative 5e-6 |
|---|---|---:|---:|
| Replicate 3: 14837T-CM-3 / CAFs-3 | 9/8 = 1.125 | 23/23 | 14/23 |
| Replicate 1: 14837T-CM-1 / CAFs-1 | 11/12 = 0.916667 | 20/23 (every gene in rows 30–40 and 53–61) | 11/23 |
| Replicate 2: 14837T-CM-2 vs CAFs-2 | identical | 15/23 identical; 8/23 differ by a single-digit edit | |

The genes that match only within 0.5% are mostly small values (around 1e-5) stored with 2–3 significant figures, where rounding moves the ratio by up to a few parts per thousand. No gene outside Blocks A and B shows either ratio within 0.5%.

**Concerns (secondary):**
* Replicate ordering: CAFs-1 > CAFs-2 > CAFs-3 for 60/60 genes; 14837T-CM-1 > -2 > -3 for 54/60 genes; 15376T-CM-1 < -2 < -3 for 43/60 genes.
* 15376T-CM-3 / CAFs-3 equals 2.9354099 for six genes (Ly6a, Gstm1, Apoe, Adm, Clec3b, Spp1). In the CAFs-3 and 15376T-CM-3 columns, Ly6a = 2 × Gstm1 and Apoe = 2 × Adm.

---

## Data and checksums

All 19 bundled spreadsheets (2.4 MB) are unmodified publisher files. The full list, with official download URLs and SHA-256 checksums, is in [`data/MANIFEST.md`](data/MANIFEST.md); checksums alone are in [`data/SHA256SUMS`](data/SHA256SUMS). The Nat Commun 2023 Source Data file (`MOESM6.xlsx`, 17.9 MB) is not bundled and is not used by the checks; its URL and checksum are listed in the manifest.

Files central to the findings:

| File | Publisher label | SHA-256 |
|---|---|---|
| `data/nsmb2023/MOESM6.xlsx` | Source Data Fig. 1 | `32a4df80be298a89f153f2bd1601519ab1e3cb154aba7f712b49b7f875406a9b` |
| `data/nsmb2023/MOESM12.xlsx` | Source Data Fig. 4 | `80da51bff2853dca9d7aa9de059a8d5b84b431c80323ef2efb7391a5bcb8c327` |
| `data/nsmb2023/MOESM14.xlsx` | Source Data Fig. 5 | `16ea9a4c528242b18910f6827e24aaffcb7ee6bde41316b590c821f4546786c4` |
| `data/nsmb2023/MOESM16.xlsx` | Source Data Fig. 6 | `01c9140c5193c9b98cac8e56e152cd0e4861490d837e1adb8c65a43a4cdd9652` |
| `data/nsmb2023/MOESM21.xlsx` | Source Data Extended Data Fig. 2 | `eb18c1b51271645ad44733c22db4ca21377042e060745d7945011bed20a11414` |
| `data/nsmb2023/MOESM23.xlsx` | Source Data Extended Data Fig. 3 | `dfd1ce34560e73b6a9a9ca2811f7bac33e0271f7bfc1b1fd544b9db817afd7af` |
| `data/nsmb2023/MOESM28.xlsx` | Source Data Extended Data Fig. 6 | `96547f0f29ca6a826c089be3e936ba010cbcace31f30c201743eda4001b500c5` |
| `data/nsmb2023/MOESM30.xlsx` | Source Data Extended Data Fig. 7 | `0fea4873883d483af511ccad2fe006d7e290bd3b3a26d0a4f68c1b87511b401c` |
| `data/natcommun2023/MOESM3.xlsx` | Supplementary Data 1-4 | `7f7bc0b3fa8f3286892a42b6d707ef35e0eb5f7ea5593df53533ff10c1cb09ce` |

## Reproducing

```bash
git clone https://github.com/mithril-logic/zhu-2023-source-data-audit
cd zhu-2023-source-data-audit
pip install -r scripts/requirements.txt
python3 scripts/reproduce.py             # verifies checksums and recomputes every number above
python3 scripts/reproduce.py --figures   # also regenerates the three figures in figures/
```

The script exits with status 0 only if all 52 checks pass, and prints `52/52 checks passed`. Only `openpyxl` is needed for the checks; `matplotlib` and `numpy` are needed only for `--figures`.

## Repository layout

```
README.md                 this write-up
figures/                  evidence figures (regenerated by scripts/reproduce.py --figures)
scripts/reproduce.py      verification script
scripts/requirements.txt  Python dependencies
data/                     unmodified publisher source-data spreadsheets
data/MANIFEST.md          file list, publisher labels, sizes, SHA-256, official URLs
data/SHA256SUMS           SHA-256 checksums of the bundled files
```

## Notes on figure numbering

Figure and sheet names follow the publisher's source-data labels and the sheet names inside each file (for example, `MOESM12.xlsx` is labelled "Source Data Fig. 4" and `MOESM30.xlsx` "Source Data Extended Data Fig. 7").
