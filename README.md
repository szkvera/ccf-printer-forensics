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

## Phase 0.1: Image Degradation

The first part of the implementation is a Python script that generates degraded versions of printer scans.

The script `src/degrade.py` implements:

| Method | Parameters |
|--------|------------|
| Downsampling | 75%, 50%, 25% of original dimensions |
| JPEG compression | Quality 95, 75, 50, 25 |
| Cropping | Central 75%, 50%, 25% of original dimensions |

The original images are not modified. The script saves the generated images separately and creates a CSV file containing the degradation parameters.


## Phase 0.2: DEDA Evaluation

We use DEDA to test whether known tracking-dot patterns can still be detected after image degradation.

The script `src/evaluate_deda.py` runs DEDA on the original scans and their degraded versions, and saves the results in CSV files.

### Baseline Results

The first evaluation was performed on 400 original scans from the TU Dresden dataset.

| Result | Number of scans |
|---|---:|
| Tracking pattern detected and decoded | 161 |
| No pattern detected | 239 |
| Total | 400 |

Among the detected patterns:

| Pattern | Number of scans |
|---|---:|
| Pattern 1 | 14 |
| Pattern 2 | 60 |
| Pattern 3 | 53 |
| Pattern 4 | 26 |
| Pattern 5 | 8 |

These results show how many scans DEDA was able to recognize, not necessarily how many actually contain tracking codes.

### Running the Evaluation

The evaluation requires DEDA to be installed and its `deda_parse_print` command to be available.

To evaluate the original scans:

```bash
python src/evaluate_deda.py data/original/CombinedSet data/degraded/CombinedSet results/deda/original_results.csv --originals-only
```

To evaluate both original and degraded scans:

```bash
python src/evaluate_deda.py data/original/CombinedSet data/degraded/CombinedSet results/deda/full_results.csv
```

The results will be used to compare detection rates for different downsampling levels, JPEG quality settings and cropping percentages.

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
