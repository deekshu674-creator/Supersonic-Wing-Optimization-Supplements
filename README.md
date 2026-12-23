# Supersonic-Wing-Optimization-Supplements

**Python Camber-Reconstruction Scripts & Open Tabular Supplemental Data for Multi-Constraint Supersonic Wing Optimization**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0009--6354--6872-A6CE39.svg)](https://orcid.org/0009-0009-6354-6872)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25559832.svg)](https://doi.org/10.5281/zenodo.25559832)

Open-access Python post-processing scripts (cubic-spline camber integration, $G^1$-continuous circular-family leading-edge nose closure onto NACA 0009 thickness, and engineering workflow visualization) paired with the 19 extracted tabular Excel worksheets accompanying multi-constraint supersonic delta-wing optimization manuscripts.

> **Copyright Compliance Note:** This repository intentionally **excludes** both manuscript PDFs/DOCX files and Prof. S. C. Gupta's 1988 legacy `OPSGER` FORTRAN 77 source code (`doi:10.2514/3.45656`). Only original Python post-processing utilities and open tabular chart worksheets are distributed here.

## Contents

- `scripts/generate_geometry_validation.py` — 5-stage airfoil camber + NACA 0009 thickness reconstruction visualization.
- `scripts/test_airfoil_reconstruction.py` — Standalone camber-slope integration check.
- `scripts/test_circle_family_envelope.py` — $G^1$ tangent-envelope leading-edge nose closure verification.
- `scripts/generate_flowchart.py` — Engineering optimization workflow diagram generator.
- `data/asce_supplemental_worksheets/` — 19 tabular Excel worksheets (`Microsoft_Excel_Worksheet*.xlsx`) of supersonic delta-wing design data.

## Dependencies

```bash
pip install numpy scipy matplotlib openpyxl
```

## Scientific Status

- **Verification Level:** Open data repository + standalone post-processing/geometry scripts (not a standalone PDE/panel solver).

## How to Cite This Software

If you use this software or dataset in academic research, engineering analysis, publications or derivative computational studies, please acknowledge the original software and cite the appropriate version.

- **APA:** Deekshit, M. S. (2026). *Supersonic-Wing-Optimization-Supplements* (Version 1.0.0). GitHub. https://github.com/deekshu674-creator/Supersonic-Wing-Optimization-Supplements (ORCID: https://orcid.org/0009-0009-6354-6872)
- **Underlying Legacy Method Reference:** Gupta, S. C. (1988). *OPSGER: Computer code for multi-constraint wing optimization.* Journal of Aircraft, 25(8), 760–762. https://doi.org/10.2514/3.45656

## Research Applications and External Acknowledgements

No external research applications have been registered yet.
