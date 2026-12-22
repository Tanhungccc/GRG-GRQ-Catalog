#!/usr/bin/env python3
"""Write table_checks.tex: the CatSouth redshift comparison and the aligned-pair control.

usage: make_new_tables.py PAPER_DIR     (reads catsouth_redshifts.csv and m_aligned_pairs_null.json from catalog/)
"""
import csv, json, sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

C = Path(__file__).resolve().parents[1]
C = C / "catalog" if (C / "catalog").is_dir() else C
R = [r for r in csv.DictReader(open(C / "catsouth_redshifts.csv", encoding="utf-8")) if r["z_type"] == "z_phot" and r["matched"] == "1"]
N = json.loads((C / "m_aligned_pairs_null.json").read_text(encoding="utf-8"))
K = N["rings"]["10-30"]
def q(v, n):  # round once, from the stored value
    return str(Decimal(str(v)).quantize(Decimal(1).scaleb(-n), ROUND_HALF_UP))


rows = "\n".join(
    f"{r['name'].split()[0]} {r['name'].split()[1]} & {r['z_adopted'].replace('±', '$!pm$')} & {r['z_gaia']} & {r['z_catsouth']} & "
    f"{q(r['z_catsouth_min'], 2)}--{q(r['z_catsouth_max'], 2)} & {q(r['d5_adopted_mpc'], 3)} & {q(r['d5_catsouth_mpc'], 3)} !!".replace("_", "!_").replace("-", "$-$", 0) for r in R)
p = lambda v: q(v, 3) if v < 0.9995 else "1"
al = "\n".join(
    f"{b.replace('-', '--')} & {N['all_pairs'][i]} & {K['aligned'][i]} & ${q(K['aligned_mean'][i], 1)}!pm{q(K['aligned_std'][i], 1)}$ & {p(K['p_one_sided'][i])} & {p(K['p_bonferroni4'][i])} !!" for i, b in enumerate(N["bins"]))
t = r"""\begin{table*}
\centering
\begin{minipage}[t]{0.58\textwidth}
\centering
\captionof{table}{Photometric redshifts of Table~\ref{tab:t2_zphot} hosts in other catalogues. CatSouth is the ensemble value of \citet{Fu2025}, matched within $2''$; the range is that of its three methods. Gaia is the estimate of \citet{Delchambre2023}. $D_5$ is the $5\sigma$ size at the adopted and at the CatSouth redshift; for \texttt{B4\_5} it is given at $z=1.396$. The other five hosts are not in CatSouth.}
\label{tab:catsouth}
\scriptsize
\setlength{\tabcolsep}{2.5pt}
\begin{tabular}{l r r r c r r}
\hline
 & & & \multicolumn{2}{c}{CatSouth} & \multicolumn{2}{c}{$D_5$ (Mpc)} \\
Name & Adopted $z$ & Gaia & $z$ & Range & Adopted & CatSouth \\
\hline
@ROWS@
\hline
\end{tabular}
\end{minipage}\hfill
\begin{minipage}[t]{0.39\textwidth}
\centering
\captionof{table}{Pairs of the EMU search with both lobes aligned with the source axis (deconvolved major axis $\ge8''$, position angle within $20^\circ$), compared with shifted cores ($10'$--$30'$, @N@ realisations). Probabilities are one-sided; $p_4$ is Bonferroni-corrected over the four bins.}
\label{tab:aligned}
\scriptsize
\setlength{\tabcolsep}{2.5pt}
\begin{tabular}{c r r r r r}
\hline
Separation & All & \multicolumn{2}{c}{Aligned pairs} & & \\
($''$) & pairs & Observed & Shifted cores & $p$ & $p_4$ \\
\hline
@AL@
\hline
\end{tabular}
\end{minipage}
\end{table*}
"""
t = t.replace("@ROWS@", rows).replace("@AL@", al).replace("@N@", str(K["n"])).replace("!!", r"\\").replace("!", "\\")
(Path(sys.argv[1]) / "table_checks.tex").write_text(t, encoding="ascii", newline="\n")
