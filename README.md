# \# CCF Printer Forensics

# 

# This repository contains the Python scripts and experiments for our Cyber Crime and Forensics project at the University of Amsterdam.

# 

# \## Project Overview

# 

# The project investigates hidden tracking codes in colour laser printer documents, focusing on whether current printers still use known yellow-dot patterns and how reliably these patterns can be detected under different conditions.

# 

# We also aim to investigate printers without visible yellow tracking dots, looking for other possible repeating patterns using signal processing methods.

# 

# The project includes:

# \- Testing existing tracking-dot detection methods on public datasets.

# \- Collecting and analysing prints from available colour laser printers.

# \- Evaluating how scanning, compression and cropping affect tracking-dot detection.

# \- Investigating possible tracking patterns using Fourier analysis and autocorrelation.

# \- Comparing the results with normal printing artifacts.

# 

# \## Phase 0 — Image Degradation

# 

# The first part of the implementation focuses on building a Python pipeline to generate degraded versions of printer scans.

# 

# The script `src/degrade.py` currently implements three types of degradation:

# 

# | Method | Parameters |

# |---|---|

# | Downsampling | 75%, 50%, 25% of original dimensions |

# | JPEG compression | Quality 95, 75, 50, 25 |

# | Cropping | Central 75%, 50%, 25% of original dimensions |

# 

# The original images are not modified. The script processes each image and saves the generated versions in a separate directory.

# 

# It also creates a CSV file containing the original filename, degradation method, parameter and output filename.

# 

# \### Image Metadata

# 

# The script avoids automatically converting all images to RGB, since this could change the information we want to analyse.

# 

# It attempts to preserve the original colour profile and resolution metadata where supported. For downsampling, the DPI is adjusted according to the scaling factor, while cropping keeps the original DPI.

# 

# JPEG compression is skipped for unsupported image modes.

# 

# Some image formats and bit depths may not be fully supported by Pillow, so these limitations have to be considered when analysing the results.

# 

# \## Repository Structure

# 

# ```text

# ccf-printer-forensics/

# ├── data/

# │   ├── original/

# │   └── degraded/

# ├── results/

# ├── src/

# │   └── degrade.py

# ├── tests/

# ├── requirements.txt

# └── README.md

# ```

# 

# The `data/` and `results/` directories are excluded from Git to avoid uploading large datasets or potentially sensitive forensic information.

# 

# \## Setup

# 

# The project uses Python 3 and the packages listed in `requirements.txt`.

# 

# Create and activate a virtual environment:

# 

# ```bash

# python -m venv .venv

# ```

# 

# On Linux:

# 

# ```bash

# source .venv/bin/activate

# ```

# 

# On Windows Git Bash:

# 

# ```bash

# source .venv/Scripts/activate

# ```

# 

# Install the dependencies:

# 

# ```bash

# python -m pip install -r requirements.txt

# ```

# 

# \## Usage

# 

# Place the original scanned images in `data/original/`.

# 

# Run the degradation script from the repository root:

# 

# ```bash

# python src/degrade.py data/original data/degraded

# ```

# 

# The generated images and `degradation\_log.csv` will be saved in `data/degraded/`.

# 

# Supported input formats are PNG, JPEG and TIFF.

# 

# \## Dataset

# 

# We plan to use the TU Dresden DFD Printer Dataset, particularly the Yellow Dot Investigation Data Set.

# 

# Dataset: https://dfd.inf.tu-dresden.de/dataset/

# 

# The dataset is not included in this repository because of its size. Experiments using the full dataset will be run on a separate server.

# 

# \## Next Steps

# 

# \- Test the degradation pipeline on printer scans from the TU Dresden dataset.

# \- Check the generated images and their metadata.

# \- Run DEDA on original and degraded scans.

# \- Compare detection and decoding success under different degradation conditions.

# \- Implement Fourier analysis and autocorrelation to search for repeating patterns.

# \- Evaluate the method on prints from different printers.

# 

# \## References

# 

# \- Richter et al. (2018), \*Forensic Analysis and Anonymisation of Printed Documents\*.

# \- DEDA: https://github.com/dfd-tud/deda

# \- TU Dresden DFD Printer Dataset: https://dfd.inf.tu-dresden.de/dataset/

