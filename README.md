# Baseline Lab: CICIoT2023 Baseline Kit (free lite version)

A small, free version of the Baseline Lab kit for the CICIoT2023 IoT
intrusion detection dataset. It downloads the data from the official
source, cleans it, and scores a Decision Tree and a Random Forest on the
2-class or 8-class task.

This kit does not contain the dataset.

## Quick start

    pip install -r requirements.txt
    python run.py --task 8

Before that, get the data. CIC asks for a short free form on the dataset
page (https://www.unb.ca/cic/datasets/iotdataset-2023.html). Then either
put the CSV files in data/raw/, or pass the address of the file list page
to the download script:

    python scripts/download.py --url <address> --max-files 5

To try it with fake data first:

    python -m tests.make_sample --out data/sample
    python run.py --data-dir data/sample --sample-frac 1.0

Results on the fake data mean nothing. They only show that the code runs.

## Lite and full versions

| | Lite (free) | Full kit |
|---|---|---|
| Tasks | 2 and 8 class | 2, 8 and 34 class |
| Models | 2 | 7 |
| Tables | CSV | CSV, Markdown, LaTeX |
| Confusion matrices and charts | No | Yes |
| Per-class report and run log for your methods section | No | Yes |
| Class balancing and self-test | No | Yes |

## Citing the dataset

Please cite the dataset paper when you use the data. A BibTeX entry is in
CITATION.bib.

## Licence

MIT for the code. The dataset is used under the terms set by the Canadian
Institute for Cybersecurity.
