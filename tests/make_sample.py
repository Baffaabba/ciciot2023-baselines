"""Make small fake CSV files shaped like CICIoT2023, for testing the kit.

The numbers are random. Results on this data mean nothing; it only checks
that the code runs from start to end.
"""
import argparse
import os

import numpy as np
import pandas as pd

from baselinelab.labels import GROUPS_8

COLUMNS = [
    "flow_duration", "Header_Length", "Protocol Type", "Duration", "Rate", "Srate", "Drate",
    "fin_flag_number", "syn_flag_number", "rst_flag_number", "psh_flag_number",
    "ack_flag_number", "ece_flag_number", "cwr_flag_number", "ack_count", "syn_count",
    "fin_count", "urg_count", "rst_count", "HTTP", "HTTPS", "DNS", "Telnet", "SMTP", "SSH",
    "IRC", "TCP", "UDP", "DHCP", "ARP", "ICMP", "IPv", "LLC", "Tot sum", "Min", "Max",
    "AVG", "Std", "Tot size", "IAT", "Number", "Magnitue", "Radius", "Covariance",
    "Variance", "Weight",
]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="data/sample")
    p.add_argument("--files", type=int, default=3)
    p.add_argument("--rows", type=int, default=6000)
    a = p.parse_args()
    labels = [l for labs in GROUPS_8.values() for l in labs]
    rng = np.random.default_rng(0)
    centers = {l: rng.normal(0, 3, len(COLUMNS)) for l in labels}
    os.makedirs(a.out, exist_ok=True)
    for f in range(a.files):
        lab = rng.choice(labels, a.rows)
        X = np.stack([centers[l] for l in lab]) + rng.normal(0, 1.5, (a.rows, len(COLUMNS)))
        X[:, 21] = 0.0  # one column that never changes, like DHCP in some files
        df = pd.DataFrame(np.abs(X), columns=COLUMNS)
        df.loc[rng.choice(a.rows, 5, replace=False), "Rate"] = np.inf
        df.loc[rng.choice(a.rows, 5, replace=False), "IAT"] = np.nan
        df["label"] = lab
        df = pd.concat([df, df.iloc[:20]], ignore_index=True)  # some duplicates
        df.to_csv(os.path.join(a.out, f"sample_part{f:02d}.csv"), index=False)
    print(f"wrote {a.files} files to {a.out}")


if __name__ == "__main__":
    main()
