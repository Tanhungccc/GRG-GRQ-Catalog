#!/usr/bin/env python3
"""Generate PASA Paper #1 LaTeX manuscript (Draft v1.6.1-rev3), tables (from master JSON), and Crossref-verified .bib."""
import json
import os
import zipfile

ROOT = r"d:\Radio Telescope\grg discovery"
CAT_PATH = os.path.join(ROOT, "results", "phase5", "paper1_master_grg_catalog.json")
TC_PATH = os.path.join(ROOT, "results", "phase5", "track_c_null_fixed.json")
OUT_DIR = os.path.join(ROOT, "paper", "pasa_paper1")
os.makedirs(OUT_DIR, exist_ok=True)

with open(CAT_PATH, encoding="utf-8") as f:
    cat = json.load(f)
with open(TC_PATH, encoding="utf-8") as f:
    tc = json.load(f)

def tex_esc(s):
    s = str(s)
    repl = [
        ("\\", r"\textbackslash{}"),
        ("&", r"\&"),
        ("%", r"\%"),
        ("$", r"\$"),
        ("#", r"\#"),
        ("_", r"\_"),
        ("~", r"\textasciitilde{}"),
        ("^", r"\textasciicircum{}"),
        ("α", r"$\alpha$"),
        ("σ", r"$\sigma$"),
        ("μ", r"$\mu$"),
        ("µ", r"$\mu$"),
        ("±", r"$\pm$"),
        ("≈", r"$\approx$"),
        ("≤", r"$\le$"),
        ("°", r"$^\circ$"),
        ("′", r"$'$"),
        ("″", r"$''$"),
        ("−", "-"),
        ("–", "--"),
        ("—", "---"),
        ("é", r"\'{e}"),
    ]
    for a, b in repl:
        s = s.replace(a, b)
    return s

t1 = cat["table1_zspec_grgs"]
t2 = cat["table2_zphot_candidates"]
known = cat["known_redetected"]
holds = cat["holds_rejects"]

t1_rows = []
for i, r in enumerate(t1, 1):
    z_str = f"{r['z']:.3f}" if r["name"].startswith("B4_1 ") else tex_esc(r["z"])
    t1_rows.append(
        f"{i} & {tex_esc(r['name'])} & {tex_esc(r['batch'])} & "
        f"{z_str} & {tex_esc(r['d_mpc'])} & {tex_esc(r['isl'])} & "
        f"{tex_esc(r['survey'])} \\\\"
    )

t2_rows = []
for i, r in enumerate(t2, 1):
    t2_rows.append(
        f"{i} & {tex_esc(r['name'])} & {tex_esc(r['batch'])} & "
        f"{tex_esc(r['z'])} & {tex_esc(r['d_mpc'])} & {tex_esc(r['isl'])} & "
        f"{tex_esc(r['survey'])} \\\\"
    )

key_ids = ["B7A_05", "B6C_29", "B6C_14", "B6C_30", "B6C_08", "#11", "#23", "N8", "M14", "B5C_11"]
t3_rows = []
for r in known:
    t3_rows.append(
        f"{tex_esc(r['name'])} & {tex_esc(r['batch'])} & PRIOR\\_GRG & "
        r"Re-detected \citet{VillarrealHernandez2018}; excluded from new candidate count \\"
    )
# Concise, complete Table 3 summaries (no mid-word truncation)
t3_concise = {
    "B6C_30": "L1 peak coincides with a bright blue-white QSO/AGN with a 12.9$\\sigma$ VLASS point core (remaining C+L2 $\\approx 0.5$\\,Mpc).",
    "B6C_14": "L1 (32.7$\\sigma$ EMU, 4.8$\\sigma$ VLASS) coincides ($r=0.0''$) with a bright warm-orange mid-IR AGN in unWISE-neo7.",
    "B6C_29": "L2 (114.9$\\sigma$ EMU, 21.7$\\sigma$ VLASS) coincides ($r=0.0''$) with a bright warm-orange mid-IR AGN in unWISE-neo7.",
    "B7A_05": "Apparent L2 matches PKS~0101$-$025 (SDSS~J010417.17$-$021538.5), an independent $z_{\\rm spec}=2.03184$ quasar (470.9$\\sigma$ VLASS double).",
    "B6C_08": "Weak 6.7$\\sigma$ core, circular unbridged L1, and bright unWISE-neo7/LS-DR10 counterpart on L2.",
    "#11": "Downgraded from Table~1: SSW lobe peak P2 ($84''$) lies within $r\\approx 0$--$1''$ of a mid-IR/optical source in unWISE-neo7.",
    "#23": "Downgraded from Table~1: NW lobe peak P2 ($45''$) coincides ($r=0.0''$) with a mid-IR/optical source in unWISE-neo7.",
    "N8": "Downgraded from Table~1: NE lobe peak P2 ($84''$, 338$\\sigma$) coincides ($r=0.0''$) with a mid-IR/optical source in unWISE-neo7.",
    "M14": "Downgraded from Table~1: SE lobe peak P1 ($76''$, 91$\\sigma$) coincides ($r=0.0''$) with a mid-IR/optical source in unWISE-neo7.",
    "B5C_11": "Downgraded from Table~1: NW lobe peak P2 ($62''$) coincides ($r=0.0''$) with a mid-IR/optical source in unWISE-neo7.",
}
for r in holds:
    k = r["name"].split()[0]
    if k in t3_concise:
        disp = "HOLD\\_INT" if r["status"] == "CANDIDATE_HOLD_INTERLOPER" else tex_esc(r["status"])
        t3_rows.append(
            f"{tex_esc(r['name'])} & {tex_esc(r['batch'])} & {disp} & {t3_concise[k]} \\\\"
        )

tables_tex = r"""% Auto-generated from paper1_master_grg_catalog.json (v1.6.1-rev3)
\begin{table*}
\centering
\caption{Candidate giant radio galaxy and quasar systems with spectroscopic host redshifts ($z_{\rm spec}$; $N = 28$). Zero hosts coincide within $120''$ with the 17,925-row compilation from nine VizieR GRG/GRQ catalogs. Seven \textsc{arXiv} retry queries lacked the exact short-name coordinate substring and require alias re-verification; live \textsc{SIMBAD} checks, exact-coordinate \textsc{NED} re-query, and automated full-text literature audits remain open. For \texttt{B4\_1 J021240-0839}, I provisionally adopt the visually inspected DR16Q redshift $z=0.880$ \citep{Lyke2020} without assigning the DR16 pipeline uncertainty (see text).}
\label{tab:t1_zspec}
\footnotesize
\setlength{\tabcolsep}{4pt}
\begin{tabularx}{\textwidth}{r l l r c c >{\RaggedRight\arraybackslash}X}
\hline
\# & Name & Batch & $z_{\rm spec}$ & $D_{\rm proj}$ (Mpc) & Islands & Survey / Tile \\
\hline
""" + "\n".join(t1_rows) + r"""
\hline
\end{tabularx}
\end{table*}

\begin{table*}
\centering
\caption{Candidate giant radio systems with photometric or estimated redshifts ($z_{\rm phot}$; $N = 16$). Zero hosts coincide within $120''$ with the nine VizieR GRG/GRQ datasets searched. Projected linear sizes $D_{\rm proj}$ depend on $z_{\rm phot}$ and are therefore segregated from Table~\ref{tab:t1_zspec}. The 12 entries without $\pm\sigma_z$ come from \textsc{Milliquas~v8} photometric estimates (\texttt{MQ\_PHOT:R/RX/qR}), which do not report individual redshift uncertainties. \texttt{J034021.6-311352} coincides ($2.09''$) with the unredshifted X-shaped candidate [BPM2022]~J0340$-$3113 \citep{Bhukta2022}.}
\label{tab:t2_zphot}
\footnotesize
\setlength{\tabcolsep}{3.5pt}
\begin{tabularx}{\textwidth}{r l l r >{\RaggedRight\arraybackslash}p{4.6cm} c >{\RaggedRight\arraybackslash}X}
\hline
\# & Name & Batch & $z_{\rm phot}$ & $D_{\rm proj}$ (Mpc) & Islands & Survey / Tile \\
\hline
""" + "\n".join(t2_rows) + r"""
\hline
\end{tabularx}
\end{table*}

\begin{table*}
\centering
\caption{Re-detected prior GRG (excluded from new candidate count) and key interloper rejections/downgrades identified during multi-wavelength vetting. \texttt{HOLD\_INT} denotes \texttt{CANDIDATE\_HOLD\_INTERLOPER}. The full 53-entry processing ledger (25 rejections, 20 holds, 5 downgrades, 3 NaN retries) is included in the local v1.6.1-rev3 Zenodo candidate package.}
\label{tab:t3_interlopers}
\footnotesize
\setlength{\tabcolsep}{4pt}
\begin{tabularx}{\textwidth}{l l l >{\RaggedRight\arraybackslash}X}
\hline
Name & Batch & Disposition & Summary of Evidence \\
\hline
""" + "\n".join(t3_rows) + r"""
\hline
\end{tabularx}
\end{table*}
"""
with open(os.path.join(OUT_DIR, "tables_generated.tex"), "w", encoding="utf-8", newline="\n") as f:
    f.write(tables_tex)

b60 = tc["bins"][0]
main_tex = r"""\documentclass[10pt,a4paper,twocolumn]{article}
\usepackage[margin=1.8cm]{geometry}
\usepackage{graphicx}
\usepackage{amsmath,amssymb}
\usepackage{natbib}
\usepackage{hyperref}
\usepackage{booktabs}
\usepackage{tabularx}
\usepackage{ragged2e}
\usepackage{url}

\title{A Southern-Sky Catalog of 44 Candidate Giant Radio Galaxy and Quasar Systems from Public ASKAP Archival Data}
\author{Tan Hung Nguyen\thanks{ORCID: \url{https://orcid.org/0009-0005-7802-7881}. Email: \texttt{seseiu25010@student.hcmiu.edu.vn} (institutional); \texttt{nicknguyen123462@gmail.com} (permanent).}\\[4pt]
\small Department of Physics, International University, Vietnam National University Ho Chi Minh City, Vietnam}
\date{Draft v1.6.1-rev3 --- Prepared for \textit{Publications of the Astronomical Society of Australia (PASA)}}

\begin{document}
\maketitle

\begin{abstract}
I report 44 candidate giant radio galaxy and quasar (GRG/GRQ) systems ($D_{\rm proj} \ge 0.7$\,Mpc under \textit{Planck} 2018 cosmology) identified in public Australian Square Kilometre Array Pathfinder (\textbf{ASKAP}) continuum cutouts from the CSIRO ASKAP Science Data Archive (CASDA), spanning the EMU, RACS, FLASH, and WALLABY surveys. The catalog strictly separates 28 systems with spectroscopic redshifts ($z_{\rm spec}$) for the proposed hosts (Table~\ref{tab:t1_zspec}) from 16 systems with photometric or estimated redshifts ($z_{\rm phot}$; Table~\ref{tab:t2_zphot}). No proposed host coincides within $120''$ with any entry in the 17,925-row compilation from nine public VizieR GRG/GRQ datasets; one re-detected published giant (\texttt{B4\_7 J034208$-$0435}) is excluded. Saved \textsc{arXiv} API JSON logs cover all 44/44 systems with zero relevant coordinate-string hits (15 previously throttled/unlogged systems retried on 2026-12-21 at HTTP~200). Multi-wavelength interloper screening combining DESI Legacy Imaging Surveys DR10 (LS-DR10), unWISE-neo7, VLASS quick-look cutouts, and quasar/optical catalogs (\textsc{Milliquas~v8}, \textsc{SDSS DR16Q}, \textsc{Gaia DR3}) excluded multiple projected radio-loud AGN---including a $z_{\rm spec}=3.0964$ candidate whose apparent second lobe coincides with the independent $z_{\rm spec}=2.03184$ quasar PKS~0101$-$025---and downgraded five former Table~1 candidates pending follow-up. On Track~C, the $60''$--$120''$ separation bin shows an aligned-pair excess over azimuthally randomized controls ($""" + f"{b60['ratio_az']:.2f}\\times" + r"""$; parametric Poisson tail $p_{\rm Pois} = """ + f"{b60['p_az']:.1e}" + r"""$, empirical permutation floor $p_{\rm perm} \ge 1/21 = 0.0476$ for 20 Monte Carlo draws). Physical lobe--host associations, \textsc{SIMBAD} checks (all four official TAP mirrors returned service errors on 2026-12-21), and automated full-text literature audits remain subject to follow-up.
\end{abstract}

\noindent\textbf{Keywords:} galaxies: active --- galaxies: jets --- radio continuum: galaxies --- catalogues --- surveys --- ASKAP

\section{Introduction}
Giant radio galaxies and quasars (GRGs/GRQs) are traditionally defined as radio-loud active galactic nuclei (AGN) whose projected linear sizes exceed $D_{\rm proj} = 0.7$\,Mpc. Because their diffuse lobes and bridges are frequently broken into disconnected islands by automated source finders, systematic archival searches in modern wide-field ASKAP continuum surveys \citep{McConnell2020,Norris2021,Allison2022,Duchesne2023,Duchesne2024} continue to uncover previously overlooked megaparsec-scale candidates.

In this catalog paper, I report 44 candidate GRG/GRQ systems mined from public CASDA/ASKAP continuum cutouts near the South Galactic Pole (SGP) and equatorial southern strips. Rather than relying solely on optical blank-sky inspection to validate lobe components, I document an explicit multi-wavelength anti-interloper vetting workflow designed to catch projected radio-loud quasars and mid-infrared-bright dust-obscured AGN before catalog admission. Throughout this work I adopt a flat $\Lambda$CDM cosmology from \citet{Planck2020}.

\section{Data and Selection Workflow}
\subsection{Public ASKAP Continuum Data}
All native radio measurements were performed on public total-intensity (\texttt{taylor.0}) continuum cutouts retrieved from CASDA across four ASKAP survey programs: the Evolutionary Map of the Universe \citep[EMU;][]{Norris2021}, the Rapid ASKAP Continuum Survey \citep[RACS-mid;][]{Duchesne2023,Duchesne2024}, the First Large Absorption Survey in HI \citep[FLASH;][]{Allison2022}, and WALLABY. Quoted flux densities inherit survey-level systematic calibration uncertainties ($\approx 6\%$ for RACS-mid near field center and $\approx 10\%$ for RACS-high mosaics \citep{Duchesne2025}, increasing toward tile edges).

\subsection{Optical, Mid-Infrared, and Redshift Data}
Host associations and component vetting combined optical imaging from LS-DR10, mid-infrared imaging from unWISE-neo7, high-resolution 3\,GHz quick-look cutouts from VLASS, quasar/spectroscopic catalogs \citep[\textsc{Milliquas~v8};][]{Flesch2023}, SDSS DR16Q, Gaia DR3, and photometric redshifts from \citet{Duncan2022} where spectroscopic redshifts were unavailable. To prevent inflated size claims, systems with only $z_{\rm phot}$ are isolated in Table~\ref{tab:t2_zphot}.

\subsection{Separation Excess Over Null Controls}
To verify that automated candidate-pair selection captures genuine physical radio doubles rather than chance sky alignments, Figure~\ref{fig:trackc} compares observed aligned pairs in Track~C ($""" + f"{tc['n_cores']:,}" + r"""$ cores, $""" + f"{tc['n_groups']:,}" + r"""$ groups) against perpendicular ($90^\circ$) and azimuthally randomized Monte Carlo ($20\times$, seed \texttt{""" + str(tc['seed']) + r"""}) null controls. Only the $60''$--$120''$ separation bin exhibits an aligned-pair excess: $""" + str(b60['real']) + r"""$ observed pairs versus $""" + f"{b60['az_mc20_mean']:.2f} \\pm {b60['az_mc20_std']:.2f}" + r"""$ azimuthal null ($""" + f"{b60['ratio_az']:.2f}\\times" + r"""$, parametric Poisson tail $p_{\rm Pois} = """ + f"{b60['p_az']:.1e}" + r"""$ assuming fixed $\lambda = 55.75$ and uncorrelated counts across 4 bins; empirical permutation minimum $p_{\rm perm} \ge 1/(20+1) = 0.0476$) and $""" + str(b60['perp90_fixed']) + r"""$ perpendicular pairs ($""" + f"{b60['ratio_perp90']:.2f}\\times" + r"""$, $p_{\rm Pois} = """ + f"{b60['p_perp90']:.4f}" + r"""$). This ensemble statistic does not establish the purity of individual systems.

\section{Novelty Verification and Anti-Interloper Protocol}
Each candidate underwent four verification gates prior to admission:
\begin{enumerate}
    \item \textbf{VizieR GRG/GRQ Cross-Match:} Positional matching ($r \le 120''$) against 17,925 entries compiled from nine public VizieR GRG/GRQ catalogs. All 44 catalog systems return zero matches; one re-detected published giant \citep[\texttt{B4\_7 J034208$-$0435};][]{VillarrealHernandez2018} is explicitly excluded (Table~\ref{tab:t3_interlopers}).
    \item \textbf{Literature Checks (\textsc{SciX}/NASA ADS \& \textsc{arXiv}):} Saved \textsc{arXiv} API JSON logs return HTTP~200 for all 44/44 catalog systems (including 15 retried on 2026-12-21 in \texttt{casda\_p5\_arxiv15\_retry.json}), with zero relevant coordinate-string hits. However, post-hoc audit found that 7 of the 15 retry queries (\texttt{\#1}, \texttt{\#31}, \texttt{\#12}, \texttt{\#7}, \texttt{\#3}, \texttt{\#29}, \texttt{\#13}) lacked the exact \texttt{hhmmss-ddmm} short-name substring (truncated rather than rounded coordinates) and therefore require alias re-verification before novelty screening can be considered closed. Coordinate-string queries cannot detect sources listed solely inside external VizieR/FITS/PDF supplements or with shifted centroid labels; manual \textsc{SciX}/NASA ADS checks were performed for candidate vetting, while automated full-text ADS audits and live \textsc{SIMBAD} checks remain open.
    \item \textbf{Multi-Wavelength Anti-Interloper Gate:} Candidate lobe peaks were inspected using matched \textsc{LS-DR10} + \textsc{unWISE-neo7} + \textsc{VLASS} cutouts together with \textsc{Milliquas~v8}, \textsc{SDSS DR16Q}, and \textsc{Gaia DR3} queries. Optical-only blank sky proved insufficient: mid-IR sources in \textsc{unWISE-neo7} and independent AllWISE cross-matches caught several projected radio-loud AGN near candidate lobe peaks (Table~\ref{tab:t3_interlopers}).
    \item \textbf{Conservative Processing Ledger:} All 53 processing records (25 rejections, 20 holds, 5 downgrades, and 3 all-NaN tile retries; not 53 independent extra systems) are retained in the accompanying ledger for transparency.
\end{enumerate}

\section{Catalog Results}
Figures~\ref{fig:sky} and~\ref{fig:dz} summarize the sky distribution and projected linear size versus redshift ($D_{\rm proj}$--$z$) plane of the 44 candidate systems. The sample concentrates around the high-latitude southern sky ($b < -20^\circ$) near the SGP, minimizing Galactic foreground confusion.

Table~\ref{tab:t1_zspec} lists the 28 candidate systems with spectroscopic host redshifts ($z_{\rm spec} \approx 0.21$--$1.92$, $D_{\rm proj} = 0.746$--$2.632$\,Mpc), including the corrected redshift of \texttt{J234258.7$-$292203} ($z_{\rm spec} = 0.8157$ from 2QZ \texttt{QUALBEST=11}; correcting a prior transcription typo of $0.964$ while preserving $D_{\rm proj} = 1.262$--$1.308$\,Mpc). Table~\ref{tab:t2_zphot} lists the 16 photometric-redshift candidates ($z_{\rm phot} \approx 0.2$--$2.3$, $D_{\rm proj} \approx 0.87$--$2.61$\,Mpc). Notably, \texttt{J034021.6$-$311352} lies $2.09''$ from the X-shaped radio candidate [BPM2022]~J0340$-$3113 \citep[][Table~1, row~10a]{Bhukta2022}, which reported angular dimensions ($188.2''/126.5''$) without a redshift or physical size; I retain it in Table~\ref{tab:t2_zphot} pending spectroscopic confirmation. Prominent examples of projected-source false positives excluded by the anti-interloper gate include \texttt{B7A\_05 J010410$-$0215}, where the putative second lobe is strongly consistent with PKS~0101$-$025 (SDSS~J010417.17$-$021538.5), an independent $z_{\rm spec} = 2.03184$ radio-loud quasar ($470.9\sigma$ VLASS $14''$ double), and five former Table~1 sources (\texttt{\#11}, \texttt{\#23}, \texttt{N8}, \texttt{M14}, \texttt{B5C\_11}) conservatively downgraded pending higher-resolution VLASS or spectroscopic follow-up.

\begin{figure}
    \centering
    \includegraphics[width=\columnwidth]{figures/fig1_sky_distribution.png}
    \caption{Equatorial sky distribution (J2000) of the 28 Table~1 $z_{\rm spec}$ candidates (filled orange circles), 16 Table~2 $z_{\rm phot}$ candidates (open blue squares), re-detected prior GRG \texttt{B4\_7} (grey diamond), and the South Galactic Pole (gold star).}
    \label{fig:sky}
\end{figure}

\begin{figure}
    \centering
    \includegraphics[width=\columnwidth]{figures/fig2_dproj_vs_z.png}
    \caption{Projected linear size $D_{\rm proj}$ versus redshift $z$ under \textit{Planck} 2018 cosmology. Error bars span the measured $3\sigma$--$5\sigma$ angular-extent range (and $1\sigma$ $z_{\rm phot}$ uncertainties where reported). The dashed line marks the canonical $0.7$\,Mpc GRG threshold.}
    \label{fig:dz}
\end{figure}

\begin{figure}
    \centering
    \includegraphics[width=\columnwidth]{figures/fig3_trackc_null.png}
    \caption{Track~C observed aligned-pair counts compared with perpendicular ($90^\circ$) and azimuthally randomized Monte Carlo ($20\times$, $\pm 1\sigma$) null controls across four angular-separation bins.}
    \label{fig:trackc}
\end{figure}

\section{Limitations and Open Checks}
\begin{itemize}
    \item \textbf{External services and \textsc{NED} query audit:} Four tested \textsc{SIMBAD} TAP endpoints returned service errors on 2026-12-21 (CDS Strasbourg primary offline / HTTP~404 following a cybersecurity incident; CfA and IDIA TAP timed out; logged in \texttt{casda\_p5\_simbad\_tap\_44.json}). In the archived \textsc{NED} TAP $120''$ cone query (\texttt{casda\_p5\_ned\_tap\_44.json}, \texttt{TOP~50}), post-hoc auditing revealed that query centers were derived from rounded source names: 28/44 centers are offset by $>15''$ and 18/44 by $>30''$ (maximum $59.52''$) relative to the input catalog coordinates, and 38/44 queries hit the \texttt{TOP~50} limit. Only 6/44 \texttt{nearest\_host\_15arcsec} entries carry a redshift (all with $|\Delta z| < 0.00024$). Accordingly, population-level \textsc{NED} claims are withheld pending an exact-coordinate, complete re-query prior to submission.
    \item \textbf{Wide-cutout verification and masks:} The four previously edge-clipped fields (\texttt{M11}, \texttt{M1} [FLASH+RACS-mid], \texttt{B4\_2}, \texttt{B4\_3}) were re-extracted as centered $12'\times12'$--$14'\times14'$ CASDA cutouts (v1.2); all five cutouts are now edge-free (\texttt{edge3}=\texttt{edge5}=\texttt{False}), with background RMS dropping $2.76$--$13.23\%$ across the five cutouts and uncapped $8$-connected anchored $3\sigma$ extents ($291.2''$--$430.1''$) logged in \texttt{edge4\_wide\_remeasure.json}. Core S/N and minimum S/N for \texttt{M11}, \texttt{M1} (FLASH), and \texttt{B4\_2} were re-measured directly on the new wide FITS cutouts in v1.6.1-rev3. For \texttt{B4\_3}, the stored corridor extents ($1.612$--$1.615$\,Mpc) correspond to Milliquas $z=0.500$, whereas Duncan~(2022) $z_{\rm phot}=0.508$ yields $1.625$--$1.629$\,Mpc for the same LAS ($256.23''$--$256.74''$). Fields \texttt{\#3}, \texttt{\#18}, and \texttt{B3\_11} still exhibit mask-sensitive LAS values.
    \item \textbf{Proximity to $0.7$\,Mpc and source-specific caveats:} In Table~\ref{tab:t1_zspec}, \texttt{B3\_11} ($0.746$--$1.130$\,Mpc; inner 1i structure only) lies only $0.046$\,Mpc above $0.7$\,Mpc at $5\sigma$; \texttt{J000416.7$-$290235} ($0.841$--$0.944$\,Mpc) and \texttt{J003132.1$-$201021} ($0.867$--$1.092$\,Mpc; Table~\ref{tab:t2_zphot}), as well as \texttt{J034021.6$-$311352} ($0.885$--$0.907$\,Mpc; Table~\ref{tab:t2_zphot}), also lie below $0.90$\,Mpc at their lower bounds. Additional caveats preserved in the catalog include \texttt{M1} (FLASH \texttt{UNCERTAIN} flag, 1i at both $3\sigma$ and $5\sigma$; RACS-mid SB72567 independently yields 2i at $3\sigma$ and 3i at $5\sigma$), \texttt{M11} (faint warm galaxies near the inner north knot), \texttt{M12} (flag set to \texttt{RECHECK\_P1}: radio peak P1 lies $10.03''$ from \texttt{mine2} L1 and overlaps a compact orange optical source and diffuse unWISE-neo7 blob on \texttt{t1\_unwise\_sheet3.png}; P2 is clean), \texttt{\#13} (soft galaxy at $r \approx 3.6''$ inside L1; flagged P2 lies $4.71''$ from SDSS QSO $z=2.54731$, detached at $5\sigma$), and \texttt{\#18} (flagged P1 lies $1.45''$ from QSO $z=0.60587$ on a separate island $>80''$ from the main region).
    \item \textbf{Photometric redshifts:} Linear sizes for Table~\ref{tab:t2_zphot} remain provisional pending spectroscopic confirmation. Twelve of the 16 entries (\texttt{B4\_4}, \texttt{B4\_6R}, and all ten \texttt{B7A\_*} sources) rely on \textsc{Milliquas~v8} photometric estimates (\texttt{MQ\_PHOT:R/RX/qR}), which do not report individual $\pm\sigma_z$ uncertainties; their classification relative to the $0.7$\,Mpc threshold therefore carries unquantified redshift uncertainty.
\end{itemize}

\paragraph{B4\_1: Redshift discrepancy.}
The proposed host of B4\_1, SDSS J021240.60$-$083911.2, has discrepant spectroscopic redshift estimates across SDSS data releases. I provisionally adopt the visually inspected DR16Q redshift of $z=0.880$ \citep{Lyke2020}, consistent with the DR16 pipeline estimate of $z=0.88570$, which carries a \texttt{ZWARNING=4} flag. The GALEX near-ultraviolet photometry and SDSS optical colours favour the lower-redshift interpretation, subject to uncertainties associated with foreground contamination and intergalactic absorption. The measured angular extent of $126.0''$--$130.2''$ corresponds to a projected linear size of $1.003$--$1.036$\,Mpc at the adopted redshift. Even under the alternative DR12Q redshift of $z=3.316317$, the inferred projected size remains $0.962$--$0.994$\,Mpc, exceeding the adopted giant radio source threshold in both cases, conditional on the proposed host and radio-component association. Independent reinspection of the original one-dimensional spectrum remains desirable.

\section*{Data Availability}
The machine-readable catalog, supporting audit records, and reproducibility materials have been prepared for archival deposition on Zenodo (v1.6.1-rev3 local candidate). A persistent DOI will be provided upon release. Native radio cutouts are publicly accessible through CASDA.

\section*{Acknowledgments}
This scientific work uses data obtained from Inyarrimanha Ilgari Bundara, the CSIRO Murchison Radio-astronomy Observatory. I acknowledge the Wajarri Yamaji People as the Traditional Owners and native title holders of the Observatory site. CSIRO's ASKAP radio telescope is part of the Australia Telescope National Facility (\url{https://ror.org/05qajvd42}). Operation of ASKAP is funded by the Australian Government with support from the National Collaborative Research Infrastructure Strategy. ASKAP uses the resources of the Pawsey Supercomputing Research Centre. Establishment of ASKAP, Inyarrimanha Ilgari Bundara, the CSIRO Murchison Radio-astronomy Observatory and the Pawsey Supercomputing Research Centre are initiatives of the Australian Government, with support from the Government of Western Australia and the Science and Industry Endowment Fund.

\section*{AI Usage Disclosure}
AI assistants (Google Gemini / Antigravity and ChatGPT / OpenAI) were used as coding, data-organization, and drafting aids during catalog compilation and manuscript preparation. No AI system is listed as an author. As the sole human author, I take full responsibility for verifying all measurements, catalog cross-matches, citations, and scientific interpretations.

\input{tables_generated.tex}

\bibliographystyle{plainnat}
\bibliography{references}
\end{document}
"""
with open(os.path.join(OUT_DIR, "main.tex"), "w", encoding="utf-8", newline="\n") as f:
    f.write(main_tex)

refs_bib = r"""@article{Planck2020,
  author = {{Planck Collaboration}},
  title = {Planck 2018 results. VI. Cosmological parameters},
  journal = {Astronomy \& Astrophysics},
  year = {2020},
  volume = {641},
  pages = {A6},
  doi = {10.1051/0004-6361/201833910}
}

@article{McConnell2020,
  author = {McConnell, D. and others},
  title = {The Rapid ASKAP Continuum Survey I: Design and first results},
  journal = {Publications of the Astronomical Society of Australia},
  year = {2020},
  volume = {37},
  pages = {e048},
  doi = {10.1017/pasa.2020.41}
}

@article{Norris2021,
  author = {Norris, R. P. and others},
  title = {The Evolutionary Map of the Universe pilot survey},
  journal = {Publications of the Astronomical Society of Australia},
  year = {2021},
  volume = {38},
  pages = {e046},
  doi = {10.1017/pasa.2021.42}
}

@article{Allison2022,
  author = {Allison, J. R. and others},
  title = {The First Large Absorption Survey in HI (FLASH): I. Science goals and survey design},
  journal = {Publications of the Astronomical Society of Australia},
  year = {2022},
  volume = {39},
  pages = {e010},
  doi = {10.1017/pasa.2022.3}
}

@article{Duncan2022,
  author = {Duncan, K. J.},
  title = {All-purpose, all-sky photometric redshifts for the Legacy Imaging Surveys Data Release 8},
  journal = {Monthly Notices of the Royal Astronomical Society},
  year = {2022},
  volume = {512},
  pages = {3662},
  doi = {10.1093/mnras/stac608}
}

@article{Duchesne2023,
  author = {Duchesne, S. W. and others},
  title = {The Rapid ASKAP Continuum Survey IV: Continuum imaging at 1367.5 MHz and the first data release of RACS-mid},
  journal = {Publications of the Astronomical Society of Australia},
  year = {2023},
  volume = {40},
  pages = {e034},
  doi = {10.1017/pasa.2023.31}
}

@article{Flesch2023,
  author = {Flesch, E. W.},
  title = {The Million Quasars (Milliquas) Catalogue, v8},
  journal = {The Open Journal of Astrophysics},
  year = {2023},
  volume = {6},
  pages = {49},
  doi = {10.21105/astro.2308.01505}
}

@article{Duchesne2024,
  author = {Duchesne, S. W. and others},
  title = {The Rapid ASKAP Continuum Survey V: Cataloguing the sky at 1367.5 MHz and the second data release of RACS-mid},
  journal = {Publications of the Astronomical Society of Australia},
  year = {2024},
  volume = {41},
  pages = {e003},
  note = {Published online 2023},
  doi = {10.1017/pasa.2023.60}
}

@article{Duchesne2025,
  author = {Duchesne, S. W. and others},
  title = {The Rapid ASKAP Continuum Survey (RACS) VI: The RACS-high 1,655.5 MHz images and catalogue},
  journal = {Publications of the Astronomical Society of Australia},
  year = {2025},
  volume = {42},
  pages = {e038},
  doi = {10.1017/pasa.2025.2}
}

@article{Bhukta2022,
  author = {Bhukta, Netai and Pal, Sabyasachi and Mondal, Sushanta K.},
  title = {Search for X/Z-shaped radio sources from TGSS ADR 1},
  journal = {Monthly Notices of the Royal Astronomical Society},
  year = {2022},
  volume = {512},
  number = {3},
  pages = {4308--4323},
  doi = {10.1093/mnras/stac447}
}

@article{Lyke2020,
  author = {Lyke, Brad W. and Higley, Alexandra N. and McLane, J. N. and Schurhammer, Danielle P. and Myers, Adam D. and others},
  title = {The Sloan Digital Sky Survey Quasar Catalog: Sixteenth Data Release},
  journal = {The Astrophysical Journal Supplement Series},
  year = {2020},
  volume = {250},
  pages = {8},
  doi = {10.3847/1538-4365/aba623}
}

@article{VillarrealHernandez2018,
  author = {Villarreal Hern{\'a}ndez, A. C. and Andernach, H.},
  title = {A Search for Extended Radio Sources in 1.3 sr of the VLA Sky Survey (VLASS)},
  journal = {arXiv e-prints},
  year = {2018},
  pages = {arXiv:1808.07178},
  eprint = {1808.07178},
  archivePrefix = {arXiv}
}
"""
with open(os.path.join(OUT_DIR, "references.bib"), "w", encoding="utf-8", newline="\n") as f:
    f.write(refs_bib)

out_zip = os.path.join(ROOT, "paper", "pasa_paper1_overleaf.zip")
if os.path.exists(out_zip):
    os.remove(out_zip)
with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for root, _, files in os.walk(OUT_DIR):
        for fn in sorted(files):
            fp = os.path.join(root, fn)
            rel = os.path.relpath(fp, OUT_DIR)
            zf.write(fp, arcname=rel)

print(f"Built PASA Paper #1 v1.6.1-rev3 package: {OUT_DIR}")
print(f"  Table 1 rows: {len(t1)} | Table 2 rows: {len(t2)} | Table 3 rows: {len(t3_rows)}")
print(f"  Overleaf zip: {out_zip} ({os.path.getsize(out_zip):,} bytes)")
