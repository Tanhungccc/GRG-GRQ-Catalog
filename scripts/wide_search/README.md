# Supplementary EMU search with DESI DR1 redshifts

The seven sources are candidates and are not part of the 42-system catalogue. The rate of chance alignments among them has not been measured.

Code and inputs for the supplementary sample (Table 8, Figure 11, and Sections 2.6, 4, and 5.1 of the paper).

- `make_desi_sample.py`: measures the seven sources and writes `desi_sample.csv`, `desi_sample.json`, Table 8, and Figure 11. Its inputs are in `data/`: EMU and VLASS cutouts, DESI DR1 spectra, LS-DR10 images, and `sources.json`. Source 15 (J093027-073004) is kept in `data/` but excluded from the sample.
- `wide_search.py`: core-lobe pairing and shifted-core tests. Results are in `wide_result.json`; `want.json` lists the EMU fields.
- `null_union.py`: shifted-core test for the pairs found by either version of the search. Results are in `null_union.json`.
- `cands.json`: the 32 pairs with a lobe separation of at least 0.7 Mpc.
- `xcat3.json`: matches of the 32 pairs against recent catalogs.

`wide_search.py` and `null_union.py` need the merged EMU component tables and DESI DR1 redshift tables, which are too large to include here.

Run `python make_desi_sample.py` in this directory. In the repository, Table 8 and Figure 11 go to `paper/pasa_paper1`; in the archive package they go to `output/`. The script needs numpy, scipy, astropy, matplotlib, and Pillow.

Data sources: ASKAP/EMU images and component tables (CSIRO, CASDA), VLASS images (NRAO), DESI DR1 spectra (DESI Collaboration), and DESI Legacy Imaging Surveys DR10 images. Please cite and acknowledge them as in the paper.
