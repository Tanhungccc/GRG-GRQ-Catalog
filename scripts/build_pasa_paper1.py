#!/usr/bin/env python3
"""Generate PASA Paper #1 LaTeX manuscript, tables (from master JSON), and verified .bib."""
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

# Build Table 1 & Table 2 LaTeX
t1_rows = []
for i, r in enumerate(t1, 1):
    t1_rows.append(
        f"{i} & {tex_esc(r['name'])} & {tex_esc(r['batch'])} & "
        f"{tex_esc(r['z'])} & {tex_esc(r['d_mpc'])} & {tex_esc(r['isl'])} & "
        f"{tex_esc(r['survey'])} \\\\"
    )

t2_rows = []
for i, r in enumerate(t2, 1):
    t2_rows.append(
        f"{i} & {tex_esc(r['name'])} & {tex_esc(r['batch'])} & "
        f"{tex_esc(r['z'])} & {tex_esc(r['d_mpc'])} & {tex_esc(r['isl'])} & "
        f"{tex_esc(r['survey'])} \\\\"
    )

# Highlighted key interlopers + known GRG for Table 3
key_ids = ["B7A_05", "B6C_29", "B6C_14", "B6C_30", "B6C_08", "#11", "#23", "N8", "M14", "B5C_11"]
t3_rows = []
for r in known:
    t3_rows.append(
        f"{tex_esc(r['name'])} & {tex_esc(r['batch'])} & PRIOR\\_GRG & "
        f"Re-detected Villarreal Hern\\'andez \\& Andernach (2018), excluded \\\\"
    )
for r in holds:
    if any(r["name"].startswith(k + " ") for k in key_ids):
        short_note = r.get("note") or r.get("reason", "")
        if len(short_note) > 105:
            short_note = short_note[:102] + "..."
        t3_rows.append(
            f"{tex_esc(r['name'])} & {tex_esc(r['batch'])} & {tex_esc(r['status'])} & {tex_esc(short_note)} \\\\"
        )

tables_tex = r"""% Auto-generated from paper1_master_grg_catalog.json (v8)
\begin{table*}
\centering
\caption{Table 1: Verified spectroscopic-redshift ($z_{\rm spec}$) giant radio galaxies and quasars ($N = 28$). All systems passed 17,925-row VizieR GRG/GRQ cross-matching ($0$ hits within $120''$), \textsc{SciX}/NASA ADS novelty searches, \textsc{arXiv} API checks, and the \textsc{LS-DR10} + \textsc{unWISE-neo7} + \textsc{Milliquas~v8}/\textsc{SDSS DR16Q}/\textsc{Gaia DR3} anti-interloper gate.}
\label{tab:t1_zspec}
\small
\begin{tabular}{r l l r c c l}
\hline
\# & Name & Batch & $z_{\rm spec}$ & $D_{\rm proj}$ (Mpc) & Islands & Survey / Tile \\
\hline
""" + "\n".join(t1_rows) + r"""
\hline
\end{tabular}
\end{table*}

\begin{table*}
\centering
\caption{Table 2: Photometric-redshift ($z_{\rm phot}$) GRG candidates ($N = 16$). All systems have $0$ hits in the 17,925-row VizieR GRG/GRQ compilation and passed \textsc{SciX}/NASA ADS, \textsc{arXiv} API, and \textsc{LS-DR10} + \textsc{unWISE-neo7} vetting. Projected linear sizes $D_{\rm proj}$ depend on $z_{\rm phot}$ and are therefore segregated from Table~\ref{tab:t1_zspec}.}
\label{tab:t2_zphot}
\small
\begin{tabular}{r l l r c c l}
\hline
\# & Name & Batch & $z_{\rm phot}$ & $D_{\rm proj}$ (Mpc) & Islands & Survey / Tile \\
\hline
""" + "\n".join(t2_rows) + r"""
\hline
\end{tabular}
\end{table*}

\begin{table*}
\centering
\caption{Table 3: Re-detected prior GRG (excluded from new count) and key interloper rejections/downgrades identified by the multi-wavelength \textsc{LS-DR10} + \textsc{unWISE-neo7} + \textsc{VLASS} + \textsc{Milliquas/SDSS/Gaia} protocol. Full 53-row ledger is archived in the accompanying Zenodo v1.0 deposit.}
\label{tab:t3_interlopers}
\small
\begin{tabular}{l l l p{8.5cm}}
\hline
Name & Batch & Disposition & Summary of Evidence \\
\hline
""" + "\n".join(t3_rows) + r"""
\hline
\end{tabular}
\end{table*}
"""
with open(os.path.join(OUT_DIR, "tables_generated.tex"), "w", encoding="utf-8") as f:
    f.write(tables_tex)

b60 = tc["bins"][0]
main_tex = r"""\documentclass[10pt,a4paper,twocolumn]{article}
\usepackage[margin=1.8cm]{geometry}
\usepackage{graphicx}
\usepackage{amsmath,amssymb}
\usepackage{natbib}
\usepackage{hyperref}
\usepackage{booktabs}
\usepackage{url}

\title{A Verified Southern-Sky Catalog of 44 Giant Radio Galaxy and Quasar Candidates from Public ASKAP Archival Data}
\author{Tan Hung Nguyen\thanks{ORCID: \url{https://orcid.org/0009-0005-7802-7881}. Email: \texttt{seseiu25010@student.hcmiu.edu.vn} (institutional); \texttt{nicknguyen123462@gmail.com} (permanent).}\\[4pt]
\small Department of Physics, International University, Vietnam National University Ho Chi Minh City, Ho Chi Minh City, Vietnam}
\date{Draft v0 --- Prepared for \textit{Publications of the Astronomical Society of Australia (PASA)}}

\begin{document}
\maketitle

\begin{abstract}
I present a verified southern-sky catalog of 44 newly identified giant radio galaxy and quasar (GRG/GRQ) systems ($D_{\rm proj} \ge 0.7$\,Mpc under \textit{Planck} 2018 cosmology) mined from public Australian Square Kilometre Array Pathfinder (\textbf{ASKAP}) continuum images archived in the CSIRO ASKAP Science Data Archive (CASDA), spanning the EMU, RACS-mid, FLASH, and WALLABY surveys. The catalog strictly separates 28 spectroscopic-redshift ($z_{\rm spec}$) GRGs/GRQs (Table~\ref{tab:t1_zspec}) from 16 photometric-redshift ($z_{\rm phot}$) candidates (Table~\ref{tab:t2_zphot}). Every system passed cross-matching against 17,925 entries compiled from nine public VizieR GRG/GRQ catalogs (0 hits within $120''$), \textsc{SciX}/NASA ADS full-text novelty searches, \textsc{arXiv} API checks (44/44 clean), and a multi-wavelength anti-interloper gate combining DESI Legacy Imaging Surveys DR10 (LS-DR10), unWISE-neo7 mid-infrared cutouts, VLASS quick-look imagery, and optical/quasar catalogs (\textsc{Milliquas~v8}, \textsc{SDSS DR16Q}, and \textsc{Gaia DR3}). Applying this anti-interloper gate retroactively caught and removed multiple dust-obscured or projected radio-loud AGN interlopers---most notably rejecting a $z_{\rm spec} = 3.0964$ candidate whose apparent second lobe is the independent $z_{\rm spec} = 2.03184$ radio-loud quasar PKS~0101$-$025---and downgraded five prior Table~1 systems pending higher-resolution confirmation. A statistical separation test on the Track~C candidate pool confirms a significant aligned-pair excess over azimuthally randomized controls in the $60''$--$120''$ bin ($""" + f"{b60['ratio_az']:.2f}\\times" + r"""$, $p = """ + f"{b60['p_az']:.1e}" + r"""$). The full catalog and 53-system rejection/hold ledger are archived openly as a versioned Zenodo v1.0 dataset.
\end{abstract}

\noindent\textbf{Keywords:} galaxies: active --- galaxies: jets --- radio continuum: galaxies --- catalogues --- surveys --- ASKAP

\section{Introduction}
Giant radio galaxies and quasars (GRGs/GRQs) are traditionally defined as radio-loud active galactic nuclei (AGN) whose projected linear sizes exceed $D_{\rm proj} = 0.7$\,Mpc. Because their diffuse lobes and bridges are frequently broken into disconnected islands by automated source finders, systematic archival searches in modern wide-field ASKAP continuum surveys \citep{McConnell2020,Norris2021,Allison2022,Duchesne2023,Duchesne2024} continue to uncover previously overlooked megaparsec-scale systems.

In this catalog paper, I report 44 newly verified GRG/GRQ systems mined from public CASDA/ASKAP continuum cutouts near the South Galactic Pole (SGP) and equatorial southern strips. Rather than relying solely on optical blank-sky inspection to validate lobe components, I document an explicit multi-wavelength anti-interloper vetting workflow designed to catch projected radio-loud quasars and mid-infrared-bright dust-obscured AGN before catalog admission. Throughout this work I adopt a flat $\Lambda$CDM cosmology from \citet{Planck2020}.

\section{Data and Selection Workflow}
\subsection{Public ASKAP Continuum Data}
All native radio measurements were performed on public total-intensity (`taylor.0`) continuum cutouts retrieved from CASDA across four ASKAP survey programs: the Evolutionary Map of the Universe \citep[EMU;][]{Norris2021}, the Rapid ASKAP Continuum Survey \citep[RACS-mid;][]{Duchesne2023,Duchesne2024}, the First Large Absorption Survey in HI \citep[FLASH;][]{Allison2022}, and WALLABY. Quoted flux densities inherit survey-level systematic calibration uncertainties ($\approx 6\%$ for RACS-mid near field center and $\approx 10\%$ for RACS-high mosaics \citep{Duchesne2025}, increasing toward tile edges).

\subsection{Optical, Mid-Infrared, and Redshift Data}
Host associations and component vetting combined optical imaging from LS-DR10, mid-infrared imaging from unWISE-neo7, high-resolution 3\,GHz quick-look cutouts from VLASS, quasar/spectroscopic catalogs \citep[\textsc{Milliquas~v8};][]{Flesch2023}, SDSS DR16Q, Gaia DR3, and photometric redshifts from \citet{Duncan2022} where spectroscopic redshifts were unavailable. To prevent inflated size claims, systems with only $z_{\rm phot}$ are isolated in Table~\ref{tab:t2_zphot}.

\subsection{Separation Excess Over Null Controls}
To verify that automated candidate-pair selection captures genuine physical radio doubles rather than chance sky alignments, Figure~\ref{fig:trackc} compares observed aligned pairs in Track~C ($""" + f"{tc['n_cores']:,}" + r"""$ cores, $""" + f"{tc['n_groups']:,}" + r"""$ groups) against perpendicular ($90^\circ$) and azimuthally randomized Monte Carlo ($20\times$, seed \texttt{""" + str(tc['seed']) + r"""}) null controls. Only the $60''$--$120''$ separation bin exhibits a strong, statistically significant excess: $""" + str(b60['real']) + r"""$ observed pairs versus $""" + f"{b60['az_mc20_mean']:.2f} \\pm {b60['az_mc20_std']:.2f}" + r"""$ azimuthal null ($""" + f"{b60['ratio_az']:.2f}\\times" + r"""$, $p = """ + f"{b60['p_az']:.1e}" + r"""$) and $""" + str(b60['perp90_fixed']) + r"""$ perpendicular pairs ($""" + f"{b60['ratio_perp90']:.2f}\\times" + r"""$, $p = """ + f"{b60['p_perp90']:.4f}" + r"""$).

\section{Novelty Verification and Anti-Interloper Protocol}
Each candidate underwent four mandatory verification gates prior to admission:
\begin{enumerate}
    \item \textbf{VizieR GRG/GRQ Cross-Match:} Positional matching ($r \le 120''$) against 17,925 entries compiled from nine public VizieR GRG/GRQ catalogs. All 44 catalog systems return zero matches; one re-detected published giant (\texttt{B4\_7 J034208$-$0435}, Villarreal Hern\'andez \& Andernach 2018) is explicitly excluded (Table~\ref{tab:t3_interlopers}).
    \item \textbf{Literature Checks (\textsc{SciX}/NASA ADS \& \textsc{arXiv}):} Full-text coordinate/designation queries on \textsc{SciX}/NASA ADS and the \textsc{arXiv} \texttt{astro-ph} API verified all 44/44 systems as clean (0 prior GRG/GRQ publications; note that all 6 Batch~7 queries previously throttled with HTTP~429 completed cleanly on retry with 0 hits).
    \item \textbf{Multi-Wavelength Anti-Interloper Gate:} Candidate lobe peaks were inspected using matched \textsc{LS-DR10} + \textsc{unWISE-neo7} + \textsc{VLASS} cutouts together with \textsc{Milliquas~v8}, \textsc{SDSS DR16Q}, and \textsc{Gaia DR3} queries. Optical-only blank sky proved insufficient: blazing mid-IR sources in \textsc{unWISE-neo7} caught several dust-obscured or projected radio-loud AGN aligned precisely ($r \approx 0.0''$) with candidate lobe peaks (Table~\ref{tab:t3_interlopers}).
    \item \textbf{Conservative Hold/Reject Ledger:} Rather than silently discarding rejected systems, all 53 audited holds, rejections, and all-NaN tile retries are recorded in the public Zenodo v1.0 ledger for reproducibility.
\end{enumerate}

\section{Catalog Results}
Figures~\ref{fig:sky} and~\ref{fig:dz} summarize the sky distribution and projected linear size versus redshift ($D_{\rm proj}$--$z$) plane of the 44 newly verified systems. The sample concentrates around the high-latitude southern sky ($b < -20^\circ$) near the SGP, minimizing Galactic foreground confusion.

Table~\ref{tab:t1_zspec} lists the 28 spectroscopic-redshift GRGs/GRQs ($z_{\rm spec} \approx 0.21$--$1.92$, $D_{\rm proj} \approx 0.84$--$2.63$\,Mpc), while Table~\ref{tab:t2_zphot} lists the 16 photometric-redshift candidates ($z_{\rm phot} \approx 0.2$--$2.3$, $D_{\rm proj} \approx 0.87$--$2.61$\,Mpc). Prominent examples of false positives eliminated by the anti-interloper gate include \texttt{B7A\_05 J010410$-$0215}, where the putative second lobe is unambiguously identified as PKS~0101$-$025 (SDSS~J010417.17$-$021538.5), an independent $z_{\rm spec} = 2.03184$ radio-loud quasar ($470.9\sigma$ VLASS $14''$ double), and five former Table~1 sources (\texttt{\#11}, \texttt{\#23}, \texttt{N8}, \texttt{M14}, \texttt{B5C\_11}) conservatively downgraded pending higher-resolution VLASS or spectroscopic follow-up.

\begin{figure}
    \centering
    \includegraphics[width=\columnwidth]{figures/fig1_sky_distribution.png}
    \caption{Equatorial sky distribution (J2000) of the 28 Table~1 $z_{\rm spec}$ GRGs (filled orange circles), 16 Table~2 $z_{\rm phot}$ candidates (open blue squares), re-detected prior GRG \texttt{B4\_7} (grey diamond), and the South Galactic Pole (gold star).}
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
    \item \textbf{External service outage:} The \textsc{SIMBAD} TAP endpoint returned service errors (CDS HTTP~404 / CfA timeout) during final auditing and will be re-queried prior to final journal submission.
    \item \textbf{Source-specific caveats:} Individual caveats preserved in the machine-readable catalog include \texttt{M1} (FLASH \texttt{UNCERTAIN} flag; independently confirmed on RACS-mid SB72567), \texttt{M11} (faint warm galaxies near the inner north knot), \texttt{\#13} (soft galaxy at $r \approx 3.6''$ inside the inner L1 contour), and \texttt{B3\_11} (extent restricted to the inner 1i triple only).
    \item \textbf{Photometric redshifts:} Linear sizes for Table~\ref{tab:t2_zphot} remain provisional pending spectroscopic confirmation of their host galaxies.
\end{itemize}

\section*{Data Availability}
The machine-readable CSV tables (Tables~1--3, full 53-row hold/reject ledger, JSON master catalog, and SHA-256 checksums) are packaged as Zenodo release v1.0 (\texttt{zenodo\_v1\_catalog\_package.zip}; DOI to be inserted upon upload). Native radio cutouts are publicly accessible through CASDA.

\section*{Acknowledgments}
This scientific work uses data obtained from Inyarrimanha Ilgari Bundara, the CSIRO Murchison Radio-astronomy Observatory. I acknowledge the Wajarri Yamaji People as the Traditional Owners and native title holders of the Observatory site. CSIRO's ASKAP radio telescope is part of the Australia Telescope National Facility (\url{https://ror.org/05qajvd42}). Operation of ASKAP is funded by the Australian Government with support from the National Collaborative Research Infrastructure Strategy. ASKAP uses the resources of the Pawsey Supercomputing Research Centre. Establishment of ASKAP, Inyarrimanha Ilgari Bundara, the CSIRO Murchison Radio-astronomy Observatory and the Pawsey Supercomputing Research Centre are initiatives of the Australian Government, with support from the Government of Western Australia and the Science and Industry Endowment Fund.

\section*{AI Usage Disclosure}
AI assistants (Google Gemini / Antigravity and ChatGPT / OpenAI) were used as coding, data-organization, and drafting aids during catalog compilation and manuscript preparation. No AI system is listed as an author. As the sole human author, I take full responsibility for verifying all measurements, catalog cross-matches, citations, and scientific interpretations.

\input{tables_generated.tex}

\bibliographystyle{plainnat}
\bibliography{references}
\end{document}
"""
with open(os.path.join(OUT_DIR, "main.tex"), "w", encoding="utf-8") as f:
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
  title = {All-sky photometric redshifts in the Legacy Imaging Surveys},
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
  title = {The Million Quasars (Milliquas) v8 Catalogue},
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
"""
with open(os.path.join(OUT_DIR, "references.bib"), "w", encoding="utf-8") as f:
    f.write(refs_bib)

# Build zip for Overleaf upload
out_zip = os.path.join(ROOT, "paper", "pasa_paper1_overleaf.zip")
if os.path.exists(out_zip):
    os.remove(out_zip)
with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for root, _, files in os.walk(OUT_DIR):
        for fn in sorted(files):
            fp = os.path.join(root, fn)
            rel = os.path.relpath(fp, OUT_DIR)
            zf.write(fp, arcname=rel)

print(f"Built PASA Paper #1 package: {OUT_DIR}")
print(f"  Table 1 rows: {len(t1)} | Table 2 rows: {len(t2)} | Table 3 rows: {len(t3_rows)}")
print(f"  Overleaf zip: {out_zip} ({os.path.getsize(out_zip):,} bytes)")
