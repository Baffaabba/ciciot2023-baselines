"""Free lite version of the Baseline Lab CICIoT2023 kit.

Runs a Decision Tree and a Random Forest on the 2-class and 8-class tasks
and prints a results table. The full kit adds the 34-class task, more
models, LaTeX and Markdown tables, confusion matrices, charts and a
per-class report.
"""
import argparse
import os

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

from baselinelab.data import clean, load, make_target


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data-dir", default="data/raw")
    p.add_argument("--out", default="results")
    p.add_argument("--task", choices=["2", "8"], default="8")
    p.add_argument("--sample-frac", type=float, default=0.05)
    p.add_argument("--seed", type=int, default=42)
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)

    X, raw, _ = clean(load(a.data_dir, a.sample_frac, seed=a.seed))
    y = make_target(raw, a.task)
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=a.seed)
    models = {
        "DecisionTree": DecisionTreeClassifier(random_state=a.seed),
        "RandomForest": RandomForestClassifier(n_estimators=100, n_jobs=-1, random_state=a.seed),
    }
    rows = []
    for name, m in models.items():
        pred = m.fit(X_tr, y_tr).predict(X_te)
        rows.append({"model": name,
                     "accuracy_%": round(accuracy_score(y_te, pred) * 100, 2),
                     "macro_f1_%": round(f1_score(y_te, pred, average="macro") * 100, 2)})
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(a.out, f"lite_metrics_{a.task}class.csv"), index=False)
    print(df.to_string(index=False))


if __name__ == "__main__":
    main()
