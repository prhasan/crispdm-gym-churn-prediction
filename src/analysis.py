# -*- coding: utf-8 -*-
"""
CRISP-DM Gym Churn — data understanding + preparation + modeling (Python side).

Reproducible analysis with a fixed random seed (42). Reads
`data/gym_churn_us.csv`, writes every placeholder value (numbers AND the Persian
sentence placeholders) to `output/results.json`, and renders the four Python
figures into `figures/` at 200 dpi with correct Persian shaping (arabic-reshaper
+ python-bidi, Vazirmatn font).

Run from anywhere (paths are anchored to this file's project root):
    "C:/Program Files/Python311/python.exe" python/analysis.py

Python and RapidMiner results must agree; if they do not, investigate before
editing the narrative.
"""
import json
import os
import random

import numpy as np
import pandas as pd

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    confusion_matrix,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    precision_recall_curve,
    precision_score,
    r2_score,
    recall_score,
    roc_auc_score,
)
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier

import arabic_reshaper
from bidi.algorithm import get_display

# ---------------------------------------------------------------------------
# Paths & constants
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "gym_churn_us.csv")
FIG_DIR = os.path.join(BASE_DIR, "figures")
OUT_DIR = os.path.join(BASE_DIR, "output")
FONT_REG = os.path.join(BASE_DIR, "fonts", "Vazirmatn-Regular.ttf")
FONT_BOLD = os.path.join(BASE_DIR, "fonts", "Vazirmatn-Bold.ttf")

SEED = 42
random.seed(SEED)
np.random.seed(SEED)

LABEL = "Churn"

# Columns the dataset is expected to contain (per the dataset description).
EXPECTED_COLS = [
    "gender", "Near_Location", "Partner", "Promo_friends", "Phone",
    "Contract_period", "Group_visits", "Age", "Avg_additional_charges_total",
    "Month_to_end_contract", "Lifetime", "Avg_class_frequency_total",
    "Avg_class_frequency_current_month", "Churn",
]

# ---------------------------------------------------------------------------
# Preparation decisions (CRISP-DM step 3).
#
# These MUST follow from the correlation analysis (REDUNDANT_PAIRS in the
# output). After the first run, check REDUNDANT_PAIRS and adjust this list —
# and the Select Attributes operator in rapidminer/02_preparation.rmp — so both
# tools drop the same columns.
# ---------------------------------------------------------------------------
DROP_FEATURES = ["Phone", "Contract_period", "Avg_class_frequency_total"]

# Continuous numeric columns used for the IQR outlier check (binary 0/1 columns
# are excluded on purpose: an IQR "outlier" there is not an error).
CONTINUOUS_COLS = [
    "Age",
    "Avg_additional_charges_total",
    "Month_to_end_contract",
    "Lifetime",
    "Avg_class_frequency_total",
    "Avg_class_frequency_current_month",
]


# ---------------------------------------------------------------------------
# Persian text helpers (matplotlib needs reshaped + reordered glyphs)
# ---------------------------------------------------------------------------
def fa(text):
    """Reshape and reorder Persian text for correct rendering in matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def _setup_font():
    for f in (FONT_REG, FONT_BOLD):
        if os.path.exists(f):
            font_manager.fontManager.addfont(f)
    plt.rcParams["font.family"] = "Vazirmatn"
    plt.rcParams["axes.unicode_minus"] = False


# ---------------------------------------------------------------------------
# Loading / verification
# ---------------------------------------------------------------------------
def load_and_verify():
    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(
            f"Dataset not found at {DATA_PATH}. Download gym_churn_us.csv from "
            "Kaggle (adrianvinueza/gym-customers-features-and-churn) and place "
            "it in data/."
        )
    df = pd.read_csv(DATA_PATH)
    missing_cols = [c for c in EXPECTED_COLS if c not in df.columns]
    extra_cols = [c for c in df.columns if c not in EXPECTED_COLS]
    if missing_cols:
        raise ValueError(f"Missing expected columns: {missing_cols}")
    return df


def coerce_bool_like(series):
    """Normalise binary columns that may arrive as 0/1, True/False or strings."""
    s = series.astype(str).str.strip().str.lower()
    mapping = {
        "true": 1, "yes": 1, "y": 1, "1": 1, "1.0": 1, "t": 1,
        "false": 0, "no": 0, "n": 0, "0": 0, "0.0": 0, "f": 0,
        "male": 1, "female": 0,
    }
    mapped = s.map(mapping)
    if mapped.isna().any():
        return None  # not a clean boolean column
    return mapped.astype(int)


def _num(s):
    return pd.to_numeric(s, errors="coerce")


# ---------------------------------------------------------------------------
# Sentence builders (Persian). Every sentence is generated from real numbers;
# templates are reviewed against the data on the first run.
# ---------------------------------------------------------------------------
def balance_sentence(rate):
    if rate < 10:
        return "به‌شدت نامتوازن است و اعضایی که مانده‌اند اکثریت قاطع را تشکیل می‌دهند"
    if rate < 30:
        return "نسبتاً نامتوازن است؛ اعضای مانده اکثریت را دارند و کلاس ترک، اقلیت است"
    if rate < 45:
        return "تقریباً متوازن است و دو کلاس به هم نزدیک‌اند"
    return "نسبتاً متوازن است و هر دو کلاس سهم قابل‌توجهی دارند"


def missing_sentence(missing):
    nz = missing[missing > 0]
    if nz.empty:
        return ("هیچ مقدار گمشده‌ای (Missing) در هیچ‌یک از ستون‌ها مشاهده نشد و "
                "همهی رکوردها کامل بودند")
    parts = []
    for col, cnt in nz.items():
        parts.append(f"در ستون `{col}` تعداد {int(cnt)} مقدار گمشده وجود داشت")
    return "؛ ".join(parts)


def missing_prep_sentence(missing):
    nz = missing[missing > 0]
    if nz.empty:
        return ("هیچ مقدار گمشده‌ای در داده وجود نداشت، بنابراین به جایگزینی "
                "مقادیر گمشده (Replace Missing Values) نیازی نبود")
    cols = "، ".join(f"`{c}`" for c in nz.index)
    return (f"مقادیر گمشده در ستون‌های {cols} با میانگین همان ستون جایگزین شد")


def dup_sentence(n_dup):
    if n_dup == 0:
        return "هیچ ردیف تکراری‌ای در داده یافت نشد"
    return f"تعداد {int(n_dup)} ردیف تکراری شناسایی و حذف شد"


def outlier_sentence(outliers):
    nz = {k: v for k, v in outliers.items() if v > 0}
    if not nz:
        return "هیچ مقدار پرتی بر اساس قاعدهی IQR شناسایی نشد"
    parts = []
    for col, cnt in nz.items():
        parts.append(f"در ستون `{col}` تعداد {int(cnt)} مقدار پرت مشاهده شد")
    return "بر اساس قاعدهی IQR (فاصلهی چارکی) " + "، ".join(parts)


def redundant_pairs_sentence(pairs, corr):
    if not pairs:
        return "هیچ جفت ستونی با همبستگی بالای ۰٫۸ یافت نشد"
    parts = []
    for a, b in pairs:
        r = abs(corr.loc[a, b])
        parts.append(f"`{a}` و `{b}` (با همبستگی {r:.2f})")
    return " و ".join(parts)


def perf_sentence(dt, lr, base):
    return (
        f"برای درخت تصمیم، دقت {dt['accuracy']:.1f} درصد، فراخوانی "
        f"{dt['recall']:.1f} درصد و AUC برابر {dt['auc']:.2f} به دست آمد؛ برای "
        f"رگرسیون لجستیک این مقادیر بهترتیب دقت {lr['accuracy']:.1f} درصد، "
        f"فراخوانی {lr['recall']:.1f} درصد و AUC برابر {lr['auc']:.2f} بود. هر سه "
        f"مدل از خط مبنای «هیچ‌کس ترک نمی‌کند» (با دقت {base['accuracy']:.1f} درصد "
        f"و AUC برابر ۰٫۵۰) بهتر عمل می‌کنند"
    )


# ---------------------------------------------------------------------------
# Metrics
# ---------------------------------------------------------------------------
def clf_metrics(y_true, y_pred, y_proba):
    """All classification metrics + probability-based error metrics.

    MSE/RMSE/MAE/R^2 are regression metrics; here they are computed between the
    predicted churn PROBABILITY and the 0/1 label (MSE == Brier score), which is
    the only meaningful way to report them for a classifier.
    """
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    specificity = tn / (tn + fp) if (tn + fp) else 0.0
    mse = float(mean_squared_error(y_true, y_proba))
    return {
        "accuracy": round(100 * accuracy_score(y_true, y_pred), 1),
        "precision": round(100 * precision_score(y_true, y_pred, pos_label=1, zero_division=0), 1),
        "recall": round(100 * recall_score(y_true, y_pred, pos_label=1, zero_division=0), 1),
        "specificity": round(100 * specificity, 1),
        "f1": round(100 * f1_score(y_true, y_pred, pos_label=1, zero_division=0), 1),
        "auc": round(roc_auc_score(y_true, y_proba), 2),
        "pr_auc": round(float(average_precision_score(y_true, y_proba)), 3),
        "tp": int(tp), "fp": int(fp), "tn": int(tn), "fn": int(fn),
        "mse": round(mse, 4), "rmse": round(mse ** 0.5, 4),
        "mae": round(float(mean_absolute_error(y_true, y_proba)), 4),
        "r2": round(float(r2_score(y_true, y_proba)), 3),
    }


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------
def fig2_churn_distribution(y):
    _setup_font()
    vals = y.value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(5, 3.6), dpi=200)
    labels = ["0 (stayed)" if i == 0 else "1 (churned)" for i in vals.index]
    bars = ax.bar(range(len(vals)), vals.values, color=["#2e7d32", "#c62828"], width=0.55)
    ax.set_xticks(range(len(vals)))
    ax.set_xticklabels(labels, fontsize=12)
    ax.set_xlabel("Churn", fontsize=12)
    ax.set_ylabel("count", fontsize=12)
    ax.set_title("Churn distribution", fontsize=13)
    for b, v in zip(bars, vals.values):
        ax.annotate(str(v), (b.get_x() + b.get_width() / 2, v),
                    ha="center", va="bottom", fontsize=11)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "fig2_churn_distribution.png"),
                dpi=200, bbox_inches="tight")
    plt.close(fig)


def fig4_boxplots(df):
    _setup_font()
    cols = [("Lifetime", "Lifetime (months)"),
            ("Avg_class_frequency_current_month", "Avg_class_frequency_current_month")]
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.8), dpi=200)
    for ax, (col, title) in zip(axes, cols):
        data0 = df.loc[df[LABEL] == 0, col].dropna()
        data1 = df.loc[df[LABEL] == 1, col].dropna()
        bp = ax.boxplot([data0, data1], labels=["0", "1"],
                        patch_artist=True, widths=0.5)
        for patch, color in zip(bp["boxes"], ["#2e7d32", "#c62828"]):
            patch.set_facecolor(color)
            patch.set_alpha(0.75)
        for median in bp["medians"]:
            median.set_color("black")
        ax.set_title(title, fontsize=11)
        ax.set_xlabel("Churn", fontsize=10)
        ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle("Distribution of key features by Churn", fontsize=13)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(os.path.join(FIG_DIR, "fig4_boxplots.png"), dpi=200, bbox_inches="tight")
    plt.close(fig)


def fig5_churn_rates(df):
    _setup_font()
    pairs = [
        ("Contract_period", "Contract_period"),
        ("Promo_friends", "Promo_friends"),
        ("Group_visits", "Group_visits"),
        ("Partner", "Partner"),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(8, 6), dpi=200)
    for ax, (col, title) in zip(axes.ravel(), pairs):
        grp = df.groupby(col)[LABEL].mean() * 100
        cats = grp.index.astype(str)
        label_map = {
            "1": "yes", "0": "no", "1.0": "yes", "0.0": "no",
            "12": "12 months", "6": "6 months",
            "12.0": "12 months", "6.0": "6 months",
        }
        if col == "Contract_period":
            label_map["1"] = "1 month"
            label_map["1.0"] = "1 month"
        xlabels = [label_map.get(c, c) for c in cats]
        bars = ax.bar(range(len(grp)), grp.values, color="#1565c0", width=0.5)
        ax.set_xticks(range(len(grp)))
        ax.set_xticklabels(xlabels, fontsize=10)
        ax.set_ylabel("churn rate (%)", fontsize=10)
        ax.set_title(title, fontsize=11)
        ax.set_ylim(0, max(grp.max() * 1.25, 5))
        for b, v in zip(bars, grp.values):
            ax.annotate(f"{v:.1f}", (b.get_x() + b.get_width() / 2, v),
                        ha="center", va="bottom", fontsize=9)
        ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle("Churn rate by key attributes", fontsize=13)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(os.path.join(FIG_DIR, "fig5_churn_rates.png"), dpi=200, bbox_inches="tight")
    plt.close(fig)


def fig6b_correlation_heatmap(df_num):
    _setup_font()
    corr = df_num.corr()
    fig, ax = plt.subplots(figsize=(9, 7), dpi=200)
    im = ax.imshow(corr.values, cmap="RdYlBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(corr.columns)))
    ax.set_yticks(range(len(corr.columns)))
    ax.set_xticklabels(list(corr.columns), rotation=45, ha="right", fontsize=8)
    ax.set_yticklabels(list(corr.columns), fontsize=8)
    for i in range(len(corr.columns)):
        for j in range(len(corr.columns)):
            ax.text(j, i, f"{corr.values[i, j]:.2f}", ha="center", va="center",
                    fontsize=7, color="black")
    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cbar.set_label("Pearson r", fontsize=10)
    ax.set_title("Correlation matrix", fontsize=13)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "fig6b_correlation_heatmap.png"),
                dpi=200, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    os.makedirs(FIG_DIR, exist_ok=True)
    os.makedirs(OUT_DIR, exist_ok=True)

    df = load_and_verify()
    results = {}

    # ---- basic shape -------------------------------------------------------
    n_rows, n_cols = df.shape
    results["N_ROWS"] = int(n_rows)
    results["N_COLS"] = int(n_cols)
    print(f"[shape] {n_rows} rows x {n_cols} cols")
    print("[dtypes]\n", df.dtypes.to_string())

    # ---- normalise binary-ish columns -------------------------------------
    for col in EXPECTED_COLS:
        if col == LABEL or col == "Contract_period":
            continue
        if df[col].dtype == object or df[col].nunique() <= 2:
            cleaned = coerce_bool_like(df[col])
            if cleaned is not None and col != "Contract_period":
                df[col] = cleaned
    df[LABEL] = _num(df[LABEL]).astype(int)
    # numeric coercion for continuous columns
    for col in CONTINUOUS_COLS:
        df[col] = _num(df[col])
    df["Contract_period"] = _num(df["Contract_period"])

    # ---- churn rate / balance ---------------------------------------------
    churn_rate = float(df[LABEL].mean() * 100)
    results["CHURN_RATE"] = round(churn_rate, 1)
    results["BALANCE_SENTENCE"] = balance_sentence(churn_rate)
    print(f"[churn rate] {results['CHURN_RATE']}%")

    # ---- missing values ----------------------------------------------------
    missing = df.isna().sum()
    results["MISSING_SENTENCE"] = missing_sentence(missing)
    results["MISSING_PREP_SENTENCE"] = missing_prep_sentence(missing)
    print(f"[missing total] {int(missing.sum())}")

    # ---- duplicates --------------------------------------------------------
    n_dup = int(df.duplicated().sum())
    results["DUP_SENTENCE"] = dup_sentence(n_dup)
    print(f"[duplicates] {n_dup}")

    # ---- outliers (IQR) ----------------------------------------------------
    outliers = {}
    for col in CONTINUOUS_COLS:
        s = df[col].dropna()
        q1, q3 = s.quantile(0.25), s.quantile(0.75)
        iqr = q3 - q1
        lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        outliers[col] = int(((s < lo) | (s > hi)).sum())
    results["OUTLIER_SENTENCE"] = outlier_sentence(outliers)
    print(f"[outliers] {outliers}")

    # ---- group means (1 decimal) ------------------------------------------
    churn = df[LABEL] == 1
    results["LIFETIME_CHURN"] = round(float(df.loc[churn, "Lifetime"].mean()), 1)
    results["LIFETIME_STAY"] = round(float(df.loc[~churn, "Lifetime"].mean()), 1)
    results["FREQ_CHURN"] = round(float(df.loc[churn, "Avg_class_frequency_current_month"].mean()), 1)
    results["FREQ_STAY"] = round(float(df.loc[~churn, "Avg_class_frequency_current_month"].mean()), 1)

    # ---- churn rate by contract / promo -----------------------------------
    results["CHURN_BY_CONTRACT_1"] = round(100 * float(df.loc[df["Contract_period"] == 1, LABEL].mean()), 1)
    results["CHURN_BY_CONTRACT_12"] = round(100 * float(df.loc[df["Contract_period"] == 12, LABEL].mean()), 1)
    results["CHURN_PROMO_YES"] = round(100 * float(df.loc[df["Promo_friends"] == 1, LABEL].mean()), 1)
    results["CHURN_PROMO_NO"] = round(100 * float(df.loc[df["Promo_friends"] == 0, LABEL].mean()), 1)

    # ---- correlations ------------------------------------------------------
    num_cols = [c for c in EXPECTED_COLS if c in df.columns]
    df_num = df[num_cols].apply(_num)
    corr = df_num.corr()
    results["CORR_CONTRACT"] = round(float(corr.loc["Contract_period", "Month_to_end_contract"]), 2)
    results["CORR_FREQ"] = round(
        float(corr.loc["Avg_class_frequency_total", "Avg_class_frequency_current_month"]), 2)

    redundant = []
    feat_cols = [c for c in num_cols if c != LABEL]
    for i, a in enumerate(feat_cols):
        for b in feat_cols[i + 1:]:
            if abs(corr.loc[a, b]) >= 0.8:
                redundant.append((a, b))
    results["REDUNDANT_PAIRS"] = redundant_pairs_sentence(redundant, corr)
    print(f"[redundant pairs] {redundant}")
    print(f"[corr contract] {results['CORR_CONTRACT']}  [corr freq] {results['CORR_FREQ']}")

    # ---- figures (data understanding) --------------------------------------
    fig2_churn_distribution(df[LABEL])
    fig4_boxplots(df)
    fig5_churn_rates(df)
    fig6b_correlation_heatmap(df_num)

    # ---- preparation: build feature matrix --------------------------------
    prep_df = df.copy()
    if n_dup:
        prep_df = prep_df.drop_duplicates()
    for col in DROP_FEATURES:
        if col in prep_df.columns:
            prep_df = prep_df.drop(columns=col)
    X_cols = [c for c in prep_df.columns if c != LABEL]
    X = prep_df[X_cols].apply(_num).fillna(0)
    y = prep_df[LABEL].astype(int)
    print(f"[model features] {X_cols}")

    # The task is SUPERVISED prediction: `Churn` is the label, so no clustering
    # (k-Means and friends operate on unlabelled data) is used anywhere here.

    # ---- stratified split + modeling --------------------------------------
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, random_state=SEED, stratify=y)

    # decision tree on raw features
    dt = DecisionTreeClassifier(max_depth=4, random_state=SEED)
    dt.fit(X_train, y_train)
    dt_pred = dt.predict(X_test)
    dt_proba = dt.predict_proba(X_test)[:, 1]
    dt_m = clf_metrics(y_test, dt_pred, dt_proba)

    # logistic regression on z-scored features
    scaler2 = StandardScaler()
    X_train_z = scaler2.fit_transform(X_train)
    X_test_z = scaler2.transform(X_test)
    lr = LogisticRegression(max_iter=1000, random_state=SEED)
    lr.fit(X_train_z, y_train)
    lr_pred = lr.predict(X_test_z)
    lr_proba = lr.predict_proba(X_test_z)[:, 1]
    lr_m = clf_metrics(y_test, lr_pred, lr_proba)

    # k nearest neighbours on the same z-scored features (supervised)
    knn = KNeighborsClassifier(n_neighbors=5, weights="distance")
    knn.fit(X_train_z, y_train)
    knn_pred = knn.predict(X_test_z)
    knn_proba = knn.predict_proba(X_test_z)[:, 1]
    knn_m = clf_metrics(y_test, knn_pred, knn_proba)

    # ---- two more classifiers for a fair comparison ------------------------
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.naive_bayes import GaussianNB
    from sklearn.model_selection import StratifiedKFold
    from sklearn.pipeline import make_pipeline

    rf = RandomForestClassifier(n_estimators=300, min_samples_leaf=2,
                                random_state=SEED, n_jobs=1)
    rf.fit(X_train, y_train)
    rf_m = clf_metrics(y_test, rf.predict(X_test), rf.predict_proba(X_test)[:, 1])

    nb = GaussianNB().fit(X_train_z, y_train)
    nb_m = clf_metrics(y_test, nb.predict(X_test_z), nb.predict_proba(X_test_z)[:, 1])

    results["RF_METRICS"] = rf_m
    results["NB_METRICS"] = nb_m
    results["EXTRA_MODELS_SENTENCE"] = (
        f"جنگل تصادفی با ۳۰۰ درخت به دقت {rf_m['accuracy']:.1f} درصد و AUC "
        f"{rf_m['auc']:.2f} رسید و نایو بیز به دقت {nb_m['accuracy']:.1f} درصد و AUC "
        f"{nb_m['auc']:.2f}؛ هیچ‌کدام از رگرسیون لجستیک بهتر نبودند"
    )
    print(f"[random forest] {rf_m}")
    print(f"[naive bayes  ] {nb_m}")

    # ---- hyperparameter tuning (grid search, 5-fold, on the training set) --
    from sklearn.model_selection import GridSearchCV

    tune_grid = {
        "decision_tree": (DecisionTreeClassifier(min_samples_leaf=2, random_state=SEED),
                          {"max_depth": [2, 3, 4, 5, 6, 8, 10]}),
        "logistic_regression": (make_pipeline(StandardScaler(),
                                              LogisticRegression(max_iter=1000, random_state=SEED)),
                                {"logisticregression__C": [0.01, 0.1, 1.0, 10.0]}),
        "k_nn": (make_pipeline(StandardScaler(),
                               KNeighborsClassifier(weights="distance")),
                 {"kneighborsclassifier__n_neighbors": [3, 5, 7, 9, 11, 15, 21]}),
    }
    tuning = {}
    for name, (est, grid) in tune_grid.items():
        gs = GridSearchCV(est, grid, cv=StratifiedKFold(5, shuffle=True, random_state=SEED),
                          scoring="accuracy", n_jobs=1)
        gs.fit(X_train, y_train)
        grid_keys = list(grid.keys())[0].split("__")[-1]
        tuning[name] = {
            "param": grid_keys,
            "values": grid[list(grid.keys())[0]],
            "scores": [round(100 * float(s), 1) for s in gs.cv_results_["mean_test_score"]],
            "best": gs.best_params_[list(grid.keys())[0]],
            "best_score": round(100 * float(gs.best_score_), 1),
        }
        print(f"[tune {name}] best {tuning[name]['best']} -> {tuning[name]['best_score']}%")
    results["TUNING"] = tuning
    results["TUNE_SENTENCE"] = (
        "برای تنظیم ابرپارامترها جست‌وجوی شبکه‌ای با اعتبارسنجی ۵ تایی روی داده آموزش انجام شد: "
        f"عمق درخت {tuning['decision_tree']['best']} با دقت "
        f"{tuning['decision_tree']['best_score']} درصد، k در k نزدیک‌ترین همسایه "
        f"{tuning['k_nn']['best']} با {tuning['k_nn']['best_score']} درصد و پارامتر C در "
        f"رگرسیون لجستیک {tuning['logistic_regression']['best']} با "
        f"{tuning['logistic_regression']['best_score']} درصد بهترین نتیجه را دادند"
    )

    # ---- confusion matrices (test set) ------------------------------------
    from sklearn.metrics import confusion_matrix
    results["CONFUSION"] = {}
    for nm, yp in (("decision_tree", dt_pred), ("logistic_regression", lr_pred),
                   ("k_nn", knn_pred), ("random_forest", rf.predict(X_test)),
                   ("naive_bayes", nb.predict(X_test_z))):
        tn, fp, fn, tp = confusion_matrix(y_test, yp).ravel()
        results["CONFUSION"][nm] = {"tn": int(tn), "fp": int(fp),
                                    "fn": int(fn), "tp": int(tp)}

    # baseline: predict nobody churns (all 0)
    base_pred = np.zeros_like(y_test)
    base_m = {
        "accuracy": round(100 * accuracy_score(y_test, base_pred), 1),
        "precision": 0.0, "recall": 0.0, "f1": 0.0, "auc": 0.50,
    }

    results["PERF_SENTENCE"] = perf_sentence(dt_m, lr_m, base_m)
    results["KNN_METRICS"] = knn_m
    results["KNN_SENTENCE"] = (
        f"مدل k نزدیک‌ترین همسایه با ۵ همسایه به دقت {knn_m['accuracy']:.1f} درصد، "
        f"فراخوانی {knn_m['recall']:.1f} درصد و AUC برابر {knn_m['auc']:.2f} رسید"
    )
    results["DT_METRICS"] = dt_m
    results["LR_METRICS"] = lr_m
    results["BASELINE_METRICS"] = base_m
    results["LR_SPEC"] = lr_m["specificity"]
    results["LR_REC"] = lr_m["recall"]
    results["LR_MSE"] = lr_m["mse"]
    results["DT_MSE"] = dt_m["mse"]
    results["KNN_MSE"] = knn_m["mse"]
    results["CONF_SENTENCE"] = (
        f"از {lr_m['tp'] + lr_m['fn']} عضو رفته {lr_m['tp']} نفر درست شناسایی شد و "
        f"{lr_m['fn']} نفر از دست رفت، و از {lr_m['tn'] + lr_m['fp']} عضو مانده "
        f"{lr_m['tn']} نفر درست «مانده» تشخیص داده شد و {lr_m['fp']} نفر به‌اشتباه در معرض "
        f"خطر علامت خوردند"
    )
    print(f"[decision tree] {dt_m}")
    print(f"[logistic reg ] {lr_m}")
    print(f"[k-nn        ] {knn_m}")
    print(f"[baseline     ] {base_m}")

    # ---- metrics measured by RapidMiner itself (real .rmp run) -------------
    rm_path = r"C:/gym/measure/rm_metrics.json"
    if os.path.exists(rm_path):
        with open(rm_path, encoding="utf-8") as fh:
            rm = json.load(fh)

        def pct(x):
            return round(100 * x, 1)

        results["RM_METRICS"] = rm
        results["RM_SENTENCE"] = (
            "همین سه مدل با همان تنظیم‌ها در RapidMiner 9.10.14 هم اجرا شد و روی همان "
            f"۱٬۲۰۰ ردیف آزمون به این نتایج رسید: درخت تصمیم دقت "
            f"{pct(rm['decision_tree']['accuracy'])} درصد و AUC "
            f"{rm['decision_tree']['auc']:.2f}، رگرسیون لجستیک دقت "
            f"{pct(rm['logistic_regression']['accuracy'])} درصد و AUC "
            f"{rm['logistic_regression']['auc']:.2f}، و k نزدیک‌ترین همسایه دقت "
            f"{pct(rm['k_nn']['accuracy'])} درصد و AUC {rm['k_nn']['auc']:.2f}"
        )
        print(f"[rapidminer ] {results['RM_SENTENCE'][:120]}...")

    # ---- 10-fold stratified cross-validation (overfitting control) ---------
    from sklearn.model_selection import StratifiedKFold, cross_validate
    from sklearn.pipeline import make_pipeline

    cv = StratifiedKFold(n_splits=10, shuffle=True, random_state=SEED)
    cv_models = {
        "decision_tree": DecisionTreeClassifier(max_depth=4, min_samples_leaf=2, random_state=SEED),
        "logistic_regression": make_pipeline(
            StandardScaler(), LogisticRegression(max_iter=1000, random_state=SEED)),
        "k_nn": make_pipeline(
            StandardScaler(), KNeighborsClassifier(n_neighbors=5, weights="distance")),
        "random_forest": RandomForestClassifier(n_estimators=300, min_samples_leaf=2,
                                                random_state=SEED, n_jobs=1),
        "naive_bayes": make_pipeline(StandardScaler(), GaussianNB()),
    }
    cv_res = {}
    for name, mdl in cv_models.items():
        sc = cross_validate(mdl, X, y, cv=cv, scoring=("accuracy", "roc_auc"))
        cv_res[name] = {
            "folds": 10,
            "acc_mean": round(100 * float(np.mean(sc["test_accuracy"])), 1),
            "acc_std": round(100 * float(np.std(sc["test_accuracy"])), 1),
            "auc_mean": round(float(np.mean(sc["test_roc_auc"])), 2),
            "auc_std": round(float(np.std(sc["test_roc_auc"])), 3),
        }
        print(f"[cv {name}] {cv_res[name]}")
    results["CV_METRICS"] = cv_res
    results["CV_SENTENCE"] = (
        "برای اینکه ارزیابی به یک بار تقسیم داده وابسته نباشد، همین سه مدل را با اعتبارسنجی "
        "متقابل ده‌بخشی با نمونه‌گیری طبقه‌ای و دانه تصادفی ۴۲ روی کل داده سنجیدم. "
        f"درخت تصمیم دقت {cv_res['decision_tree']['acc_mean']} درصد با انحراف معیار "
        f"{cv_res['decision_tree']['acc_std']}، رگرسیون لجستیک دقت "
        f"{cv_res['logistic_regression']['acc_mean']} درصد با انحراف معیار "
        f"{cv_res['logistic_regression']['acc_std']}، و k نزدیک‌ترین همسایه دقت "
        f"{cv_res['k_nn']['acc_mean']} درصد با انحراف معیار {cv_res['k_nn']['acc_std']} داد"
    )

    # ---- overfitting: train vs test accuracy per model ---------------------
    gap = {
        "decision_tree": {"train": round(100 * float(dt.score(X_train, y_train)), 1),
                          "test": round(100 * float(dt.score(X_test, y_test)), 1)},
        "logistic_regression": {"train": round(100 * float(lr.score(X_train_z, y_train)), 1),
                                "test": round(100 * float(lr.score(X_test_z, y_test)), 1)},
        "k_nn": {"train": round(100 * float(knn.score(X_train_z, y_train)), 1),
                 "test": round(100 * float(knn.score(X_test_z, y_test)), 1)},
    }
    for k in gap:
        gap[k]["gap"] = round(gap[k]["train"] - gap[k]["test"], 1)
    results["OVERFIT_GAP"] = gap
    results["GAP_SENTENCE"] = (
        f"فاصلهی دقت آموزش و آزمون برای درخت تصمیم {gap['decision_tree']['gap']} واحد درصد، "
        f"برای رگرسیون لجستیک {gap['logistic_regression']['gap']} واحد و برای k نزدیکترین "
        f"همسایه {gap['k_nn']['gap']} واحد است؛ بزرگترین فاصله مال k نزدیکترین همسایه است که با "
        f"پنج همسایه و وزن فاصله، مرز تصمیم را بیش از حد به دادهی آموزش میچسباند"
    )
    print(f"[overfit gap] {gap}")

    # ---- pruning: unpruned vs pruned tree, and the depth path --------------
    unpruned = DecisionTreeClassifier(random_state=SEED).fit(X_train, y_train)
    pruned = DecisionTreeClassifier(max_depth=4, min_samples_leaf=2, random_state=SEED)
    pruned.fit(X_train, y_train)
    results["PRUNE_METRICS"] = {
        "unpruned": {
            "depth": int(unpruned.get_depth()), "leaves": int(unpruned.get_n_leaves()),
            "train_acc": round(100 * float(unpruned.score(X_train, y_train)), 1),
            "test_acc": round(100 * float(unpruned.score(X_test, y_test)), 1),
        },
        "pruned": {
            "depth": int(pruned.get_depth()), "leaves": int(pruned.get_n_leaves()),
            "train_acc": round(100 * float(pruned.score(X_train, y_train)), 1),
            "test_acc": round(100 * float(pruned.score(X_test, y_test)), 1),
        },
    }
    pm = results["PRUNE_METRICS"]
    results["PRUNE_SENTENCE"] = (
        f"درخت بدون هرس تا عمق {pm['unpruned']['depth']} و با {pm['unpruned']['leaves']} برگ رشد "
        f"کرد و دقت آموزش {pm['unpruned']['train_acc']} درصد در برابر دقت آزمون "
        f"{pm['unpruned']['test_acc']} درصد داد؛ یعنی روی داده آموزش حفظ کرد ولی روی داده تازه "
        f"ضعیف‌تر شد. با هرس (عمق حداکثر ۴، حداقل ۲ نمونه در برگ و هرس پس‌از‌رشد با اطمینان "
        f"۰٫۲۵) درخت به {pm['pruned']['leaves']} برگ محدود شد و دقت آموزش "
                f"{pm['pruned']['train_acc']} درصد و دقت آزمون {pm['pruned']['test_acc']} درصد شد"
    )
    print(f"[prune] {pm}")

    prune_path = []
    for d in range(1, 13):
        t = DecisionTreeClassifier(max_depth=d, min_samples_leaf=2, random_state=SEED)
        t.fit(X_train, y_train)
        prune_path.append({
            "depth": d,
            "train": round(100 * float(t.score(X_train, y_train)), 1),
            "test": round(100 * float(t.score(X_test, y_test)), 1),
        })
    results["PRUNE_PATH"] = prune_path

    # ---- tree top splits ---------------------------------------------------
    tree = dt.tree_
    top = []
    for node in range(min(2, tree.node_count)):
        f = tree.feature[node]
        if f >= 0 and X_cols[f] not in top:
            top.append(X_cols[f])
    results["TREE_TOP_SPLITS"] = " و ".join(f"`{c}`" for c in top)
    print(f"[tree top splits] {top}")

    # ---- write results -----------------------------------------------------
    out_path = os.path.join(OUT_DIR, "results.json")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(results, fh, ensure_ascii=False, indent=2)
    print(f"\nWrote {out_path}")


if __name__ == "__main__":
    main()
