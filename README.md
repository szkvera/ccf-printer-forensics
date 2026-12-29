
# CCF Printer Forensics

Python scripts and experiments for our Cyber Crime and Forensics group project at the University of Amsterdam.

The project investigates tracking codes in printer documents, whether these codes can identify individual printers, and how reliably they can be detected.

This repository contains our evaluation of the DEDA toolkit using the TU Dresden printer dataset. The experiments focus on how downsampling, JPEG compression and cropping affect tracking dot detection.

## Dataset

We used the [TU Dresden DFD Printer Dataset](https://dfd.inf.tu-dresden.de/dataset/), specifically the Yellow Dot Investigation dataset.

For the evaluation, we processed 400 original scans. The dataset includes printer metadata such as manufacturer, model and tracking dot pattern type.

The original scans and generated degraded images are not included in this repository due to their size.

## Implementation

The main Python scripts are located in `src/`.

| Script | Description |
|--------|-------------|
| `degrade.py` | Generates downsampled, JPEG-compressed and cropped images |
| `evaluate_deda.py` | Runs DEDA on original and degraded scans |
| `check_baseline.py` | Compares original DEDA results with dataset metadata |
| `analyze_results.py` | Calculates robustness results and finds unexpected detections |
| `check_additional_detections.py` | Compares new detections and pattern mismatches with dataset labels |

The scripts use Pillow for image processing, pandas for analysing the results and DEDA for tracking dot detection.

### Image degradation

We generated ten degraded images for each original scan:

| Method | Parameters |
|--------|------------|
| Downsampling | 75%, 50%, 25% of original dimensions |
| JPEG compression | Quality 95, 75, 50, 25 |
| Cropping | Central 75%, 50%, 25% of original dimensions |

Downsampling uses Lanczos resampling. The script also attempts to preserve ICC profiles and adjusts DPI metadata where appropriate.

The original images are not modified.

### DEDA evaluation

We used the `deda_parse_print` command to test whether DEDA could recognize known trackin dot patterns.

The evaluation script saves the detection status, pattern number and whether DEDA reported decoding.

Decoded printer identifiers are not stored in the evaluation CSV files.

In total, we evaluated 4400 images: 400 original scans and 4000 degraded versions.

## Results

### Baseline

DEDA detected and reported decoding in 161 of the 400 original scans (40.25%). No pattern was detected in the remaining 239 scans.

| Pattern | Detected scans |
|---------|---------------:|
| Pattern 1 | 14 |
| Pattern 2 | 60 |
| Pattern 3 | 53 |
| Pattern 4 | 26 |
| Pattern 5 | 8 |
| **Total** | **161** |

All 161 detected pattern numbers agreed with the labels recorded in the dataset.

### Robustness

For the robustness analysis, we used the 161 scans whose original versions were successfully detected. We counted a detection as retained only when DEDA identified the same pattern as in the original.

| Transformation | Setting | Detection retention |
|----------------|---------|--------------------:|
| Downsampling | 75% | 95.03% |
| Downsampling | 50% | 95.65% |
| Downsampling | 25% | 80.75% |
| Cropping | 75% | 74.53% |
| Cropping | 50% | 31.68% |
| Cropping | 25% | 20.50% |
| JPEG | Quality 95 | 40.37% |
| JPEG | Quality 75 | 16.15% |
| JPEG | Quality 50 | 7.45% |
| JPEG | Quality 25 | 3.11% |

Downsampling had a relatively small effect on detection, while JPEG compression caused much larger losses. Cropping also reduced detection, especially when only a small part of the original page remained.

### Additional detections

We also found:

- 70 degraded images where DEDA detected a pattern that was not recognized in the original scan.
- 61 of these detections matched the pattern recorded in the dataset, while nine did not.
- 11 cases where DEDA reported a different pattern after JPEG compression.

These cases show that image transformations can sometimes change DEDA's classification rather than simply preventing detection.

The results do not establish whether every reported detection is correct.

## Repository Structure

```text
ccf-printer-forensics/
├── src/
│   ├── degrade.py
│   ├── evaluate_deda.py
│   ├── check_baseline.py
│   ├── analyze_results.py
│   └── check_additional_detections.py
├── reports/
│   ├── baseline/
│   │   ├── original_results.csv
│   │   └── summary.txt
│   └── degradation/
│       ├── full_results.csv
│       ├── robustness_summary.csv
│       ├── new_detections.csv
│       ├── pattern_mismatches.csv
│       └── additional_detections.txt
├── requirements.txt
├── .gitignore
└── README.md
```

The `data/` and `results/` directories are excluded from Git. The `reports/` directory contains exported results from the completed experiments.

## Setup

The experiments were run on an Ubuntu server using Python.

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the Python dependencies:

```bash
python -m pip install -r requirements.txt
```

DEDA must also be installed separately, and the `deda_parse_print` command must be available in the active environment.

See the [DEDA repository](https://github.com/dfd-tud/deda) for its installation instructions.

## Running the Experiments

The commands below assume that the TU Dresden dataset is extracted to `data/original/CombinedSet/` and that the metadata file `DataSet.csv` is present.

### 1. Generate degraded images

```bash
python src/degrade.py data/original/CombinedSet data/degraded/CombinedSet
```

The script generates ten modified versions of each image and saves a degradation log.

### 2. Evaluate the original scans

```bash
python src/evaluate_deda.py data/original/CombinedSet data/degraded/CombinedSet results/deda/original_results.csv --originals-only
```

### 3. Evaluate all images

```bash
python src/evaluate_deda.py data/original/CombinedSet data/degraded/CombinedSet results/deda/full_results.csv
```

### 4. Analyse the results

```bash
python src/check_baseline.py
python src/analyze_results.py
python src/check_additional_detections.py
```

The analysis scripts use paths under `results/deda/`. The exported CSV files in `reports/` can be copied into those locations if the evaluation is not being rerun.

The additional-detections analysis also requires the TU Dresden `DataSet.csv` metadata file.

## Limitations and Future Work

The results describe DEDA's behaviour on the tested dataset and transformations, not its accuracy across all colour laser printers.

Detection retention was measured only for scans that DEDA recognized in their original form. The reported decoding status was not independently verified against the complete printer identifiers.

Possible future work includes examining unexpected detections individually, comparing different resizing methods and JPEG chroma-subsampling settings, and checking whether the same results occur across multiple scans from the same printer.

## References

- Richter et al. (2018), *Forensic Analysis and Anonymisation of Printed Documents*.
- [DEDA toolkit](https://github.com/dfd-tud/deda)
- [TU Dresden DFD Printer Dataset](https://dfd.inf.tu-dresden.de/dataset/)
