# CCF Printer Forensics

Python scripts and experiments for our Cyber Crime and Forensics project at the University of Amsterdam.

## Project Overview

This project investigates hidden tracking codes in colour laser printer documents. We focus on whether current printers still use known yellow-dot patterns, what information these patterns contain, and how reliably they can be detected after image degradation.

We also investigate printers without visible yellow dots, looking for other possible tracking patterns.

Our main tasks are:
- Validate existing methods using the TU Dresden printer dataset.
- Collect and analyse scans from available colour laser printers.
- Test the effects of downsampling, JPEG compression and cropping.
- Compare detection results using DEDA.
- Search for other repeating patterns using Fourier analysis and autocorrelation.

## Phase 0: Image Degradation

The first part of the implementation is a Python script that generates degraded versions of printer scans.

The script `src/degrade.py` implements:

| Method | Parameters |
|--------|------------|
| Downsampling | 75%, 50%, 25% of original dimensions |
| JPEG compression | Quality 95, 75, 50, 25 |
| Cropping | Central 75%, 50%, 25% of original dimensions |

The original images are not modified. The script saves the generated images separately and creates a CSV file containing the degradation parameters.

### Image Metadata

The script avoids automatically converting images to RGB and attempts to preserve their original ICC colour profile and resolution metadata.

For downsampling, the DPI is adjusted according to the scaling factor. For cropping, the original DPI is kept.

JPEG compression is skipped for unsupported image modes.

## Repository Structure

```text
ccf-printer-forensics/
├── data/
│   ├── original/
│   └── degraded/
├── results/
├── src/
│   └── degrade.py
├── tests/
├── requirements.txt
└── README.md
```

The `data/` and `results/` directories are excluded from Git.

## Setup

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Linux:

```bash
source .venv/bin/activate
```

Or on Windows Git Bash:

```bash
source .venv/Scripts/activate
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

## Usage

Place the original scans in `data/original/`, then run:

```bash
python src/degrade.py data/original data/degraded
```

The generated images and `degradation_log.csv` will be saved in `data/degraded/`.

Supported input formats: PNG, JPEG and TIFF.

## Dataset

We use the [TU Dresden DFD Printer Dataset](https://dfd.inf.tu-dresden.de/dataset/), particularly the Yellow Dot Investigation Data Set.

The dataset is not included in the repository due to its size. Larger experiments will be run on a separate server.

## Next Steps

- Test the pipeline on real printer scans.
- Run DEDA on original and degraded images.
- Compare detection and decoding success under different conditions.
- Implement Fourier analysis and autocorrelation.
- Evaluate the method on prints from different printers.

## References

- Richter et al. (2018), *Forensic Analysis and Anonymisation of Printed Documents*.
- [DEDA toolkit](https://github.com/dfd-tud/deda)
- [TU Dresden DFD Printer Dataset](https://dfd.inf.tu-dresden.de/dataset/)
