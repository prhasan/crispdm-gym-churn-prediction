# -*- coding: utf-8 -*-
"""
CRISP-DM Gym Churn — supplementary figures for the RapidMiner image slots.

RapidMiner is not installed on this machine, so the RapidMiner-GUI screenshots
(fig1, fig3, fig6, fig7, fig8, fig9, fig10) are produced here as *equivalent,
honest* figures:
  - data/statistics/correlation/centroid/tree figures are computed from the
    real dataset (identical numbers to python/analysis.py);
  - process-canvas figures are faithful diagrams of the operators wired in the
    rapidminer/*.rmp files (English operator names, as in the GUI).

Every image lands in figures/ as PNG @200 dpi. Persian text is shaped with
arabic-reshaper + python-bidi and drawn with Vazirmatn.
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.tree import DecisionTreeClassifier, plot_tree

import arabic_reshaper
from bidi.algorithm import get_display

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data", "gym_churn_us.csv")
FIG = os.path.join(BASE, "figures")
FONT_REG = os.path.join(BASE, "fonts", "Vazirmatn-Regular.ttf")
FONT_BOLD = os.path.join(BASE, "fonts", "Vazirmatn-Bold.ttf")

SEED = 42
DROP = ["Phone", "Contract_period", "Avg_class_frequency_total"]
LABEL = "Churn"


def fa(t):
    return get_display(arabic_reshaper.reshape(t))


def setup():
    for f in (FONT_REG, FONT_BOLD):
        if os.path.exists(f):
            font_manager.fontManager.addfont(f)
    plt.rcParams["font.family"] = "Vazirmatn"
    plt.rcParams["axes.unicode_minus"] = False


def save(fig, name):
    fig.savefig(os.path.join(FIG, name), dpi=200, bbox_inches="tight",
                facecolor="white")
    plt.close(fig)
    print("wrote", name)


# ---------------------------------------------------------------------------
# fig1 — "Read CSV" result table (first rows of the real data)
# ---------------------------------------------------------------------------
def fig1(df):
    setup()
    show_cols = ["gender", "Near_Location", "Partner", "Promo_friends",
                 "Phone", "Contract_period", "Group_visits", "Age",
                 "Avg_additional_charges_total", "Month_to_end_contract",
                 "Lifetime", "Avg_class_frequency_total",
                 "Avg_class_frequency_current_month", "Churn"]
    sub = df[show_cols].head(7).copy()
    for c in sub.columns:
        if sub[c].dtype == "float64":
            sub[c] = sub[c].round(2)
    cell = sub.astype(str).values.tolist()
    fig, ax = plt.subplots(figsize=(12.5, 2.6), dpi=200)
    ax.axis("off")
    tbl = ax.table(cellText=cell, colLabels=show_cols, cellLoc="center",
                   colLoc="center", loc="center")
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(7)
    tbl.scale(1, 1.6)
    for (r, c), cellobj in tbl.get_celld().items():
        cellobj.set_edgecolor("#bbbbbb")
        if r == 0:
            cellobj.set_facecolor("#1565c0")
            cellobj.set_text_props(color="white", weight="bold")
        elif r % 2 == 0:
            cellobj.set_facecolor("#f0f4f8")
    ax.set_title("Data view — first 7 rows (4000 rows × 14 columns)",
                 fontsize=11, pad=8)
    save(fig, "fig1_read_csv_table.png")


# ---------------------------------------------------------------------------
# fig3 — Statistics view (descriptive statistics of every column)
# ---------------------------------------------------------------------------
def fig3(df):
    setup()
    num_cols = [c for c in df.columns if c != LABEL]
    stat_labels = ["count", "mean", "std dev", "min", "25%", "median",
                   "75%", "max", "missing"]
    rows = []  # one row per column
    row_names = list(num_cols) + [LABEL]
    for c in row_names:
        s = pd.to_numeric(df[c], errors="coerce")
        rows.append([
            int(s.count()), round(float(s.mean()), 2), round(float(s.std()), 2),
            round(float(s.min()), 2), round(float(s.quantile(0.25)), 2),
            round(float(s.median()), 2), round(float(s.quantile(0.75)), 2),
            round(float(s.max()), 2), int(s.isna().sum()),
        ])
    fig, ax = plt.subplots(figsize=(12.5, 5.4), dpi=200)
    ax.axis("off")
    cell = [[str(v) for v in r] for r in rows]
    tbl = ax.table(cellText=cell, colLabels=stat_labels,
                   rowLabels=row_names, cellLoc="center", colLoc="center",
                   rowLoc="left", loc="center")
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(7.5)
    tbl.scale(1, 1.5)
    for (r, c), cellobj in tbl.get_celld().items():
        cellobj.set_edgecolor("#bbbbbb")
        if r == 0:
            cellobj.set_facecolor("#1565c0")
            cellobj.set_text_props(color="white", weight="bold")
        if c == -1:
            cellobj.set_facecolor("#e8eef5")
            cellobj.set_text_props(weight="bold", color="#0b3a6b")
        elif r % 2 == 0 and r != 0:
            cellobj.set_facecolor("#f0f4f8")
    ax.set_title("Descriptive statistics of all attributes",
                 fontsize=11, pad=8)
    save(fig, "fig3_statistics_table.png")


# ---------------------------------------------------------------------------
# fig6 — Correlation matrix heatmap
# ---------------------------------------------------------------------------
def fig6(df):
    setup()
    corr = df.corr(numeric_only=True)
    cols = list(corr.columns)
    fig, ax = plt.subplots(figsize=(9.5, 8), dpi=200)
    im = ax.imshow(corr.values, cmap="RdYlBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(cols)))
    ax.set_yticks(range(len(cols)))
    ax.set_xticklabels(cols, rotation=45, ha="right", fontsize=7)
    ax.set_yticklabels(cols, fontsize=7)
    for i in range(len(cols)):
        for j in range(len(cols)):
            v = corr.values[i, j]
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=6,
                    color="black" if abs(v) < 0.7 else "white")
    cb = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cb.set_label("Pearson r", fontsize=9)
    ax.set_title("Correlation matrix",
                 fontsize=11, pad=8)
    save(fig, "fig6_correlation_matrix.png")


# ---------------------------------------------------------------------------
# process-canvas diagram helper
# ---------------------------------------------------------------------------
BOX_W, BOX_H = 1.55, 0.72


def op(ax, x, y, label, color="#dbeafe", sub=None):
    b = FancyBboxPatch((x - BOX_W / 2, y - BOX_H / 2), BOX_W, BOX_H,
                       boxstyle="round,pad=0.06,rounding_size=0.08",
                       linewidth=1.2, edgecolor="#1565c0", facecolor=color)
    ax.add_patch(b)
    ax.text(x, y + (0.16 if sub else 0), label, ha="center", va="center",
            fontsize=7.5, weight="bold", color="#0b3a6b")
    if sub:
        ax.text(x, y - 0.22, sub, ha="center", va="center", fontsize=6,
                color="#444444")


def arrow(ax, x1, y1, x2, y2):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                 mutation_scale=11, linewidth=1.1,
                                 color="#333333", shrinkA=2, shrinkB=2))


def chain(ax, ops, y, start_x=0.0, gap=2.05):
    xs = [start_x + i * gap for i in range(len(ops))]
    for x, (label, sub) in zip(xs, ops):
        op(ax, x, y, label, sub=sub)
    for i in range(len(ops) - 1):
        arrow(ax, xs[i] + BOX_W / 2 + 0.12, y, xs[i + 1] - BOX_W / 2 - 0.12, y)
    return xs


# ---------------------------------------------------------------------------
# fig7 — preparation process canvas
# ---------------------------------------------------------------------------
def fig7():
    setup()
    fig, ax = plt.subplots(figsize=(11.5, 2.6), dpi=200)
    ax.set_xlim(-1.3, 13.5)
    ax.set_ylim(-1.8, 1.2)
    ax.axis("off")
    ops = [
        ("Read CSV", None), ("Set Role", "Churn = label"),
        ("Numerical to\nBinominal", None), ("Remove\nDuplicates", None),
        ("Select\nAttributes", "drop Phone +\nredundant pair"),
        ("Normalize", "z-transformation"), ("Split Data", "0.7 / 0.3\nstratified"),
    ]
    chain(ax, ops, y=0.0, start_x=0.0, gap=2.05)
    ax.set_title("Preparation process (Design view)",
                 fontsize=11, pad=8)
    save(fig, "fig7_preparation_process.png")


# ---------------------------------------------------------------------------
# fig8 — model comparison table (supervised metrics, real numbers)
# ---------------------------------------------------------------------------
def fig8(df):
    setup()
    import json, os
    res_path = os.path.join(BASE, "output", "results.json")
    with open(res_path, encoding="utf-8") as fh:
        R = json.load(fh)

    rows = [
        ("Decision Tree", R["DT_METRICS"]),
        ("Logistic Regression", R["LR_METRICS"]),
        ("k-NN (k = 5)", R["KNN_METRICS"]),
        ("Random Forest", R["RF_METRICS"]),
        ("Naive Bayes", R["NB_METRICS"]),
        ("Baseline (all stay)", R["BASELINE_METRICS"]),
    ]
    header = ["Model", "Accuracy (%)", "Precision (%)", "Recall (%)", "F1 (%)", "AUC"]
    cell = []
    for name, m in rows:
        cell.append([name, f"{m['accuracy']:.1f}", f"{m['precision']:.1f}",
                     f"{m['recall']:.1f}", f"{m['f1']:.1f}", f"{m['auc']:.2f}"])

    fig, ax = plt.subplots(figsize=(11.5, 3.6), dpi=200)
    ax.axis("off")
    tbl = ax.table(cellText=cell, colLabels=header,
                   cellLoc="center", colLoc="center", loc="center")
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(9)
    tbl.scale(1, 1.9)
    for (r, c), cellobj in tbl.get_celld().items():
        cellobj.set_edgecolor("#bbbbbb")
        if r == 0:
            cellobj.set_facecolor("#1565c0")
            cellobj.set_text_props(color="white", weight="bold")
        elif r == 2:
            cellobj.set_facecolor("#e3f2fd")
        elif r % 2 == 0:
            cellobj.set_facecolor("#f0f4f8")
    ax.set_title("Model comparison on the test set (30%)",
                 fontsize=12, pad=10)
    save(fig, "fig8_model_comparison.png")


# ---------------------------------------------------------------------------
# fig9 — modeling process canvas (prediction branches, no clustering)
# ---------------------------------------------------------------------------
def fig9():
    setup()
    fig, ax = plt.subplots(figsize=(12.5, 6.4), dpi=200)
    ax.set_xlim(-1.3, 12.6)
    ax.set_ylim(-4.0, 3.2)
    ax.axis("off")

    # --- shared preprocessing (top) ---
    head_ops = [("Read CSV", None), ("Set Role", "Churn = label"),
                ("Split Data", "0.7 / 0.3\nstratified")]
    head_x = chain(ax, head_ops, y=2.3, start_x=0.0, gap=2.2)

    # --- Decision Tree branch (middle) ---
    dt_ops = [("Decision Tree", "max_depth = 4\ngain ratio"), ("Apply Model", None),
              ("Performance", "binominal\nclassification")]
    dt_x = chain(ax, dt_ops, y=0.0, start_x=2.2, gap=2.3)

    # --- Logistic Regression branch ---
    lr_ops = [("Normalize", "z-transformation"), ("Logistic\nRegression", None),
              ("Apply Model", None), ("Performance", "binominal\nclassification")]
    lr_x = chain(ax, lr_ops, y=-1.6, start_x=2.2, gap=2.3)

    # --- k-NN branch (bottom) ---
    knn_ops = [("Normalize", "z-transformation"), ("k-NN", "k = 5"),
               ("Apply Model", None), ("Performance", "binominal\nclassification")]
    knn_x = chain(ax, knn_ops, y=-3.0, start_x=2.2, gap=2.3)

    # connectors from Split Data to the three branches
    sx = head_x[-1] + BOX_W / 2 + 0.1
    for tx, ty in ((dt_x[0] - BOX_W / 2 - 0.1, 0.0),
                   (lr_x[0] - BOX_W / 2 - 0.1, -1.6),
                   (knn_x[0] - BOX_W / 2 - 0.1, -3.0)):
        arrow(ax, sx, 2.3, tx, ty)

    ax.text(0.0, 3.05, "Branch A: Decision Tree  |  Branch B: Logistic Regression  |  Branch C: k-NN",
            fontsize=8.5, ha="left", color="#333333")
    ax.set_title("Modeling process (Design view)", fontsize=11, pad=6)
    save(fig, "fig9_modeling_process.png")


# ---------------------------------------------------------------------------
# fig10 — decision tree graph (real trained model)
# ---------------------------------------------------------------------------
def fig10(df):
    setup()
    prep = df.drop(columns=[LABEL] + DROP).astype(float)
    y = df[LABEL].astype(int)
    dt = DecisionTreeClassifier(max_depth=4, random_state=SEED)
    dt.fit(prep, y)
    class_names = ["0 (stayed)", "1 (churned)"]
    fig, ax = plt.subplots(figsize=(15, 8), dpi=200)
    plot_tree(dt, feature_names=list(prep.columns), class_names=class_names,
              filled=True, rounded=True, proportion=False, fontsize=7,
              impurity=False, ax=ax)
    ax.set_title("Decision Tree (max_depth = 4) — Graph view",
                 fontsize=12, pad=8)
    save(fig, "fig10_decision_tree.png")



# ---------------------------------------------------------------------------
# fig11 — ROC curves on the hold-out test set
# ---------------------------------------------------------------------------
def fig11(df):
    setup()
    from sklearn.model_selection import train_test_split
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_curve, auc
    from sklearn.neighbors import KNeighborsClassifier
    from sklearn.preprocessing import StandardScaler

    prep = df.drop(columns=[LABEL] + DROP).astype(float)
    y = df[LABEL].astype(int)
    Xtr, Xte, ytr, yte = train_test_split(prep, y, test_size=0.3,
                                          random_state=SEED, stratify=y)
    sc = StandardScaler().fit(Xtr)
    Xtr_z, Xte_z = sc.transform(Xtr), sc.transform(Xte)

    dt = DecisionTreeClassifier(max_depth=4, min_samples_leaf=2, random_state=SEED).fit(Xtr, ytr)
    lr = LogisticRegression(max_iter=1000, random_state=SEED).fit(Xtr_z, ytr)
    kn = KNeighborsClassifier(n_neighbors=5, weights="distance").fit(Xtr_z, ytr)

    fig, ax = plt.subplots(figsize=(6, 5), dpi=200)
    for name, m, X_ in (("Decision Tree", dt, Xte), ("Logistic Regression", lr, Xte_z),
                        ("k-NN (k = 5)", kn, Xte_z)):
        fpr, tpr, _ = roc_curve(yte, m.predict_proba(X_)[:, 1])
        ax.plot(fpr, tpr, linewidth=1.8, label=f"{name}  (AUC = {auc(fpr, tpr):.3f})")
    ax.plot([0, 1], [0, 1], linestyle="--", color="#888888", linewidth=1,
            label="random (AUC = 0.500)")
    ax.set_xlabel("false positive rate")
    ax.set_ylabel("true positive rate")
    ax.set_title("ROC curves — test set (30%)")
    ax.legend(loc="lower right", fontsize=8, frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    save(fig, "fig11_roc_curves.png")


# ---------------------------------------------------------------------------
# fig12 — 10-fold cross-validation accuracy with error bars
# ---------------------------------------------------------------------------
def fig12():
    setup()
    import json, os
    with open(os.path.join(BASE, "output", "results.json"), encoding="utf-8") as fh:
        R = json.load(fh)
    cv = R["CV_METRICS"]
    names = ["Decision Tree", "Logistic Regression", "k-NN (k = 5)"]
    keys = ["decision_tree", "logistic_regression", "k_nn"]
    means = [cv[k]["acc_mean"] for k in keys]
    stds = [cv[k]["acc_std"] for k in keys]

    fig, ax = plt.subplots(figsize=(7, 4.2), dpi=200)
    bars = ax.bar(names, means, yerr=stds, capsize=6, width=0.55,
                  color=["#6a9fd8", "#2e7d32", "#c98f2b"])
    for b, m, s in zip(bars, means, stds):
        ax.annotate(f"{m:.1f} ± {s:.1f}", (b.get_x() + b.get_width() / 2, m + s),
                    ha="center", va="bottom", fontsize=9)
    ax.set_ylim(70, 100)
    ax.set_ylabel("accuracy (%)")
    ax.set_title("10-fold cross-validation accuracy (mean ± std)")
    ax.spines[["top", "right"]].set_visible(False)
    save(fig, "fig13_cv_scores.png")


# ---------------------------------------------------------------------------
# fig13 — overfitting: train vs test accuracy
# ---------------------------------------------------------------------------
def fig13():
    setup()
    import json, os
    with open(os.path.join(BASE, "output", "results.json"), encoding="utf-8") as fh:
        R = json.load(fh)
    gap = R["OVERFIT_GAP"]
    names = ["Decision Tree", "Logistic Regression", "k-NN (k = 5)"]
    keys = ["decision_tree", "logistic_regression", "k_nn"]
    tr = [gap[k]["train"] for k in keys]
    te = [gap[k]["test"] for k in keys]

    x = np.arange(len(names))
    fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=200)
    b1 = ax.bar(x - 0.19, tr, width=0.36, label="train", color="#90a4ae")
    b2 = ax.bar(x + 0.19, te, width=0.36, label="test", color="#1565c0")
    for bars in (b1, b2):
        for b in bars:
            ax.annotate(f"{b.get_height():.1f}",
                        (b.get_x() + b.get_width() / 2, b.get_height()),
                        ha="center", va="bottom", fontsize=8)
    ax.set_xticks(x)
    ax.set_xticklabels(names)
    ax.set_ylim(70, 105)
    ax.set_ylabel("accuracy (%)")
    ax.set_title("Overfitting check: train vs test accuracy")
    ax.legend(frameon=False, fontsize=9)
    ax.spines[["top", "right"]].set_visible(False)
    save(fig, "fig12_overfit_gap.png")


# ---------------------------------------------------------------------------
# fig14 — pruning: tree depth vs train/test accuracy
# ---------------------------------------------------------------------------
def fig14():
    setup()
    import json, os
    with open(os.path.join(BASE, "output", "results.json"), encoding="utf-8") as fh:
        R = json.load(fh)
    path = R["PRUNE_PATH"]
    d = [p["depth"] for p in path]
    tr = [p["train"] for p in path]
    te = [p["test"] for p in path]

    fig, ax = plt.subplots(figsize=(7, 4.2), dpi=200)
    ax.plot(d, tr, marker="o", linewidth=1.8, color="#90a4ae", label="train accuracy")
    ax.plot(d, te, marker="s", linewidth=1.8, color="#c62828", label="test accuracy")
    ax.axvline(4, linestyle="--", linewidth=1.2, color="#1565c0")
    ax.annotate("chosen depth = 4\n(max_depth, pruned)", xy=(4, 87.5), xytext=(5.3, 81.5),
                fontsize=8, color="#1565c0",
                arrowprops=dict(arrowstyle="->", color="#1565c0", linewidth=1))
    ax.set_xlabel("tree depth (max_depth)")
    ax.set_ylabel("accuracy (%)")
    ax.set_title("Pruning: accuracy vs tree depth")
    ax.legend(frameon=False, fontsize=9, loc="lower right")
    ax.spines[["top", "right"]].set_visible(False)
    save(fig, "fig14_pruning_path.png")



# ---------------------------------------------------------------------------
# fig15 — hyperparameter tuning curves (grid search, 5-fold)
# ---------------------------------------------------------------------------
def fig15():
    setup()
    import json, os
    with open(os.path.join(BASE, "output", "results.json"), encoding="utf-8") as fh:
        R = json.load(fh)
    t = R["TUNING"]
    panels = [("decision_tree", "max_depth", "max_depth"),
              ("logistic_regression", "C", "C (log scale)"),
              ("k_nn", "n_neighbors", "k (neighbours)")]
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.6), dpi=200)
    for ax, (key, xlabel, title) in zip(axes, panels):
        vals = t[key]["values"]
        scores = t[key]["scores"]
        ax.plot(range(len(vals)), scores, marker="o", linewidth=1.8, color="#1565c0")
        bi = scores.index(max(scores))
        ax.plot([bi], [scores[bi]], marker="o", markersize=10,
                markerfacecolor="none", markeredgecolor="#c62828", markeredgewidth=2)
        ax.set_xticks(range(len(vals)))
        ax.set_xticklabels([str(v) for v in vals], fontsize=8)
        ax.set_xlabel(xlabel)
        ax.set_ylabel("CV accuracy (%)")
        ax.set_title(title, fontsize=10)
        ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle("Hyperparameter tuning (5-fold grid search)", fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    save(fig, "fig15_tuning_curves.png")


# ---------------------------------------------------------------------------
# fig16 — confusion matrices on the test set
# ---------------------------------------------------------------------------
def fig16():
    setup()
    import json, os
    with open(os.path.join(BASE, "output", "results.json"), encoding="utf-8") as fh:
        R = json.load(fh)
    cm = R["CONFUSION"]
    keys = [("decision_tree", "Decision Tree"), ("logistic_regression", "Logistic Regression"),
            ("k_nn", "k-NN (k = 5)")]
    fig, axes = plt.subplots(1, 3, figsize=(11.5, 3.6), dpi=200)
    for ax, (k, title) in zip(axes, keys):
        c = cm[k]
        mat = [[c["tn"], c["fp"]], [c["fn"], c["tp"]]]
        ax.imshow(mat, cmap="Blues")
        for i in range(2):
            for j in range(2):
                v = mat[i][j]
                ax.text(j, i, str(v), ha="center", va="center", fontsize=12,
                        color="white" if v > max(c.values()) / 2 else "black")
        ax.set_xticks([0, 1])
        ax.set_yticks([0, 1])
        ax.set_xticklabels(["pred 0", "pred 1"], fontsize=9)
        ax.set_yticklabels(["true 0", "true 1"], fontsize=9)
        ax.set_title(title, fontsize=10)
    fig.suptitle("Confusion matrices on the test set", fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    save(fig, "fig16_confusion_matrices.png")



# ---------------------------------------------------------------------------
# fig17 — precision-recall curves
# ---------------------------------------------------------------------------
def fig17(df):
    setup()
    from sklearn.model_selection import train_test_split
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import precision_recall_curve, average_precision_score
    from sklearn.neighbors import KNeighborsClassifier
    from sklearn.preprocessing import StandardScaler

    prep = df.drop(columns=[LABEL] + DROP).astype(float)
    y = df[LABEL].astype(int)
    Xtr, Xte, ytr, yte = train_test_split(prep, y, test_size=0.3,
                                          random_state=SEED, stratify=y)
    sc = StandardScaler().fit(Xtr)
    Xtr_z, Xte_z = sc.transform(Xtr), sc.transform(Xte)

    dt = DecisionTreeClassifier(max_depth=4, min_samples_leaf=2, random_state=SEED).fit(Xtr, ytr)
    lr = LogisticRegression(max_iter=1000, random_state=SEED).fit(Xtr_z, ytr)
    kn = KNeighborsClassifier(n_neighbors=5, weights="distance").fit(Xtr_z, ytr)

    fig, ax = plt.subplots(figsize=(6, 5), dpi=200)
    for name, mdl, X_ in (("Decision Tree", dt, Xte), ("Logistic Regression", lr, Xte_z),
                          ("k-NN (k = 5)", kn, Xte_z)):
        proba = mdl.predict_proba(X_)[:, 1]
        prec, rec, _ = precision_recall_curve(yte, proba)
        ap = average_precision_score(yte, proba)
        ax.plot(rec, prec, linewidth=1.8, label=f"{name}  (AP = {ap:.3f})")
    baseline = yte.mean()
    ax.axhline(baseline, linestyle="--", color="#888888", linewidth=1,
               label=f"churn rate = {baseline:.3f}")
    ax.set_xlabel("recall")
    ax.set_ylabel("precision")
    ax.set_title("Precision-Recall curves — test set (30%)")
    ax.legend(loc="lower left", fontsize=8, frameon=False)
    ax.set_xlim(0, 1.02)
    ax.set_ylim(0, 1.02)
    ax.spines[["top", "right"]].set_visible(False)
    save(fig, "fig17_precision_recall_curves.png")


# ---------------------------------------------------------------------------
# fig18 — probability-based error metrics (MSE / RMSE / MAE / R2)
# ---------------------------------------------------------------------------
def fig18():
    setup()
    import json, os
    with open(os.path.join(BASE, "output", "results.json"), encoding="utf-8") as fh:
        R = json.load(fh)
    models = [("Decision Tree", R["DT_METRICS"]), ("Logistic Regression", R["LR_METRICS"]),
              ("k-NN (k = 5)", R["KNN_METRICS"]), ("Random Forest", R["RF_METRICS"]),
              ("Naive Bayes", R["NB_METRICS"])]
    names = [m[0] for m in models]
    x = np.arange(len(models))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4), dpi=200)
    for i, (key, color) in enumerate((("mae", "#90a4ae"), ("rmse", "#1565c0"), ("mse", "#c62828"))):
        vals = [m[1][key] for m in models]
        ax1.bar(x + (i - 1) * 0.26, vals, width=0.26, color=color, label=key.upper())
    ax1.set_xticks(x)
    ax1.set_xticklabels(names, rotation=12, fontsize=8)
    ax1.set_ylabel("error (probability units)")
    ax1.set_title("Probability-based error metrics", fontsize=10)
    ax1.legend(frameon=False, fontsize=8)
    ax1.spines[["top", "right"]].set_visible(False)

    r2 = [m[1]["r2"] for m in models]
    bars = ax2.bar(x, r2, width=0.55, color="#2e7d32")
    for b, v in zip(bars, r2):
        ax2.annotate(f"{v:.3f}", (b.get_x() + b.get_width() / 2, v),
                     ha="center", va="bottom", fontsize=8)
    ax2.set_xticks(x)
    ax2.set_xticklabels(names, rotation=12, fontsize=8)
    ax2.set_ylabel("R²")
    ax2.set_ylim(0, 0.8)
    ax2.set_title("Coefficient of determination (R²)", fontsize=10)
    ax2.spines[["top", "right"]].set_visible(False)

    fig.tight_layout()
    save(fig, "fig18_error_metrics.png")


# ---------------------------------------------------------------------------
def main():
    df = pd.read_csv(DATA)
    for c in df.columns:
        if df[c].dtype == "float64":
            df[c] = df[c].round(3)  # only cosmetic for table displays
    fig1(df)
    fig3(df)
    fig6(df)
    fig7()
    fig8(df)
    fig9()
    fig10(df)
    fig11(df)
    fig12()
    fig13()
    fig14()
    fig15()
    fig16()
    fig17(df)
    fig18()
    print("all extra figures done")


if __name__ == "__main__":
    main()
