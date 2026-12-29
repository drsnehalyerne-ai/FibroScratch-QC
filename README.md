# FibroScratch-QC

[![Live App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://fibroscratch-qc-xefqyv9khpdqkswcv3mspj.streamlit.app)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25761667.svg)](https://doi.org/10.5281/zenodo.25761667)

Automated wound-healing and scratch-assay image analyzer for human fibroblasts.

## Features
- **Gap segmentation (`src/analyzer.py`)**: Otsu thresholding with morphological cleanup to isolate cell-free scratch regions and generate contour overlays.
- **Migration metrics (`app.py`)**: Computes wound closure (%), area closed (µm²/h), and mean gap-width change (µm) between T0 and T1 timepoints.
- **Export**: Downloadable CSV summary of per-timepoint measurements.
- **Citation metadata**: Includes `CITATION.cff` and `.zenodo.json` for reproducible archival.

## Live App
Open [FibroScratch-QC on Streamlit](https://fibroscratch-qc-xefqyv9khpdqkswcv3mspj.streamlit.app), set your calibration (`µm/px`) and elapsed hours in the sidebar, and upload T0/T1 microscopy images (`PNG`, `JPG`, `TIF`).

## Citation
If you use this software, please cite the archived release:
- DOI: `10.5281/zenodo.25761667`
- Or use the **Cite this repository** button on GitHub (`CITATION.cff`).

## License
MIT License — see `LICENSE`.
