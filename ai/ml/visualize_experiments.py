"""Create report figures from saved Model Engineer experiment summaries only.

This module never fits or evaluates a model. It reads CSV/JSON artifacts and writes
PNG figures under reports/model/figures by default.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

from shared.features import CLASS_LABELS, FEATURE_NAMES

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_EXPERIMENT_DIR = ROOT / "reports" / "model" / "experiments"
DEFAULT_OUTPUT_DIR = ROOT / "reports" / "model" / "figures"

EXPECTED_MODELS = {"Baseline", "LogReg", "RandomForest", "MLP"}
EXPECTED_STRATEGIES = {
    "LogReg_initial",
    "class_weight_none",
    "class_weight_high_2",
    "grid_search_C",
}
EXPECTED_ERROR_DIRECTIONS = {
    (actual, predicted)
    for actual in CLASS_LABELS
    for predicted in CLASS_LABELS
    if actual != predicted
}

OUTPUT_NAMES = (
    "me02_perbandingan_model_cv.png",
    "me02_stabilitas_fold_cv.png",
    "me03_perbandingan_strategi.png",
    "me06_confusion_matrix_dan_metrik_kelas.png",
    "me04_tradeoff_threshold_oof.png",
    "me04_variasi_fold_threshold_oof.png",
    "me07_pasangan_kesalahan.png",
    "me07_profil_fitur_high_missed_oof.png",
)

MODEL_LABELS = {
    "Baseline": "Dummy (baseline)",
    "LogReg": "Logistic Regression",
    "RandomForest": "Random Forest",
    "MLP": "MLP",
}
STRATEGY_LABELS = {
    "LogReg_initial": "Baseline Logistic Regression",
    "class_weight_none": "Tanpa class_weight",
    "class_weight_high_2": "Bobot kelas tinggi = 2",
    "grid_search_C": "GridSearchCV untuk C",
}
PROFILE_GROUPS = ("high_correct", "high_to_medium")
PROFILE_LABELS = {
    "high_correct": "Tinggi terdeteksi",
    "high_to_medium": "Tinggi → sedang",
}


class VisualizationInputError(ValueError):
    """Raised when a saved experiment artifact is missing or malformed."""


def _read_json(directory: Path, name: str) -> dict[str, Any]:
    path = directory / name
    if not path.is_file():
        raise VisualizationInputError(f"File sumber tidak ditemukan: {path}")
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise VisualizationInputError(f"JSON tidak dapat dibaca: {path}: {error}") from error
    if not isinstance(payload, dict):
        raise VisualizationInputError(f"JSON harus berupa objek: {path}")
    return payload


def _read_csv(directory: Path, name: str, required_columns: set[str]) -> list[dict[str, str]]:
    path = directory / name
    if not path.is_file():
        raise VisualizationInputError(f"File sumber tidak ditemukan: {path}")
    try:
        with path.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            columns = set(reader.fieldnames or ())
            missing = required_columns - columns
            if missing:
                raise VisualizationInputError(
                    f"Kolom wajib tidak ada pada {path.name}: {', '.join(sorted(missing))}"
                )
            rows = list(reader)
    except (OSError, csv.Error, UnicodeError) as error:
        raise VisualizationInputError(f"CSV tidak dapat dibaca: {path}: {error}") from error
    if not rows:
        raise VisualizationInputError(f"CSV tidak berisi baris data: {path}")
    if any(None in row for row in rows):
        raise VisualizationInputError(f"Jumlah kolom CSV tidak konsisten: {path}")
    return rows


def _number(value: Any, field: str, *, minimum: float = 0, maximum: float | None = None) -> float:
    if isinstance(value, bool):
        raise VisualizationInputError(f"Nilai {field} harus berupa angka, bukan boolean.")
    try:
        number = float(value)
    except (TypeError, ValueError) as error:
        raise VisualizationInputError(f"Nilai {field} bukan angka yang valid: {value!r}") from error
    if not math.isfinite(number) or number < minimum or (
        maximum is not None and number > maximum
    ):
        limit = f" dalam rentang {minimum}–{maximum}" if maximum is not None else ""
        raise VisualizationInputError(f"Nilai {field} harus finite dan{limit}: {value!r}")
    return number


def _count(value: Any, field: str) -> int:
    number = _number(value, field)
    if not number.is_integer():
        raise VisualizationInputError(f"Nilai {field} harus berupa bilangan bulat: {value!r}")
    return int(number)


def _required(mapping: Any, keys: set[str], source: str) -> None:
    if not isinstance(mapping, dict):
        raise VisualizationInputError(f"Objek {source} harus berupa mapping JSON.")
    missing = keys - mapping.keys()
    if missing:
        raise VisualizationInputError(
            f"Field wajib tidak ada pada {source}: {', '.join(sorted(missing))}"
        )


def _load_inputs(experiment_dir: Path) -> dict[str, Any]:
    cv_columns = {
        "model",
        "cv_macro_f1_mean",
        "cv_macro_f1_std",
        "cv_recall_tinggi_mean",
        "cv_recall_tinggi_std",
        *(f"fold_{fold}_{metric}" for fold in range(1, 6) for metric in ("macro_f1", "recall_tinggi")),
    }
    improvement_columns = {
        "strategy",
        "cv_macro_f1_mean",
        "cv_macro_f1_std",
        "cv_recall_tinggi_mean",
        "cv_recall_tinggi_std",
    }
    threshold_columns = {
        "threshold",
        "macro_f1",
        "recall_tinggi",
        "precision_tinggi",
        "per_fold",
    }
    pair_columns = {"actual", "predicted", "training_oof_count", "holdout_aggregate_count"}
    profile_columns = {
        "data_scope",
        "group",
        "n",
        "feature",
        "status",
        "median",
        "q25",
        "q75",
    }

    cv_rows = _read_csv(experiment_dir, "hasil_cv.csv", cv_columns)
    improvement_rows = _read_csv(experiment_dir, "hasil_perbaikan.csv", improvement_columns)
    threshold_rows = _read_csv(
        experiment_dir, "hasil_threshold_comparison.csv", threshold_columns
    )
    error_rows = _read_csv(
        experiment_dir, "hasil_analisis_error_pairs_me07.csv", pair_columns
    )
    profile_rows = _read_csv(
        experiment_dir, "hasil_analisis_error_profiles_me07.csv", profile_columns
    )
    final_report = _read_json(experiment_dir, "hasil_evaluasi_final.json")
    error_report = _read_json(experiment_dir, "hasil_analisis_error_me07.json")

    model_names = [row["model"] for row in cv_rows]
    if set(model_names) != EXPECTED_MODELS or len(model_names) != len(EXPECTED_MODELS):
        raise VisualizationInputError(
            "hasil_cv.csv harus memuat tepat satu baris untuk Baseline, LogReg, RandomForest, dan MLP."
        )
    strategy_names = [row["strategy"] for row in improvement_rows]
    if set(strategy_names) != EXPECTED_STRATEGIES or len(strategy_names) != len(EXPECTED_STRATEGIES):
        raise VisualizationInputError("hasil_perbaikan.csv tidak memuat empat strategi ME-03 yang diharapkan.")

    for row in cv_rows:
        for metric in ("macro_f1", "recall_tinggi"):
            _number(row[f"cv_{metric}_mean"], f"{row['model']}.cv_{metric}_mean", maximum=1)
            _number(row[f"cv_{metric}_std"], f"{row['model']}.cv_{metric}_std", maximum=1)
            for fold in range(1, 6):
                _number(row[f"fold_{fold}_{metric}"], f"{row['model']}.fold_{fold}_{metric}", maximum=1)
    for row in improvement_rows:
        for metric in ("macro_f1", "recall_tinggi"):
            _number(row[f"cv_{metric}_mean"], f"{row['strategy']}.cv_{metric}_mean", maximum=1)
            _number(row[f"cv_{metric}_std"], f"{row['strategy']}.cv_{metric}_std", maximum=1)

    threshold_map: dict[float, dict[str, Any]] = {}
    for row in threshold_rows:
        threshold = _number(row["threshold"], "threshold", maximum=1)
        if threshold in threshold_map:
            raise VisualizationInputError(f"Threshold duplikat: {threshold}")
        for metric in ("macro_f1", "recall_tinggi", "precision_tinggi"):
            _number(row[metric], f"threshold {threshold} {metric}", maximum=1)
        try:
            fold_rows = json.loads(row["per_fold"])
        except json.JSONDecodeError as error:
            raise VisualizationInputError(
                f"Kolom per_fold bukan JSON valid untuk threshold {threshold}: {error}"
            ) from error
        if not isinstance(fold_rows, list) or len(fold_rows) != 5:
            raise VisualizationInputError(
                f"Threshold {threshold} harus memiliki tepat lima hasil outer fold."
            )
        folds: set[int] = set()
        for fold_row in fold_rows:
            if not isinstance(fold_row, dict):
                raise VisualizationInputError(f"Hasil per_fold threshold {threshold} tidak valid.")
            _required(fold_row, {"fold", "macro_f1", "recall_tinggi"}, "per_fold threshold")
            fold = _count(fold_row["fold"], "fold")
            if fold not in range(1, 6) or fold in folds:
                raise VisualizationInputError(f"Nomor fold threshold {threshold} tidak valid/duplikat.")
            folds.add(fold)
            for metric in ("macro_f1", "recall_tinggi"):
                _number(fold_row[metric], f"threshold {threshold}, fold {fold}, {metric}", maximum=1)
        threshold_map[threshold] = {**row, "_folds": sorted(fold_rows, key=lambda item: item["fold"])}
    if not {1.0, 0.35, 0.4}.issubset(threshold_map):
        raise VisualizationInputError("Hasil threshold harus memuat 1.00, 0.40, dan 0.35.")

    _required(final_report, {"metrics"}, "hasil_evaluasi_final.json")
    final_metrics = final_report["metrics"]
    if not isinstance(final_metrics, dict):
        raise VisualizationInputError("Field metrics pada laporan ME-06 harus berupa objek.")
    _required(
        final_metrics,
        {"n_samples", "class_order", "confusion_matrix", "classification_report"},
        "metrics ME-06",
    )
    if final_metrics["class_order"] != list(CLASS_LABELS):
        raise VisualizationInputError("Urutan kelas ME-06 berbeda dari kontrak kelas.")
    matrix = final_metrics["confusion_matrix"]
    if not isinstance(matrix, list) or len(matrix) != 3 or any(
        not isinstance(row, list) or len(row) != 3 for row in matrix
    ):
        raise VisualizationInputError("Confusion matrix ME-06 harus berukuran 3×3.")
    matrix = [[_count(value, "confusion_matrix") for value in row] for row in matrix]
    sample_count = _count(final_metrics["n_samples"], "n_samples")
    if sample_count < 1:
        raise VisualizationInputError("ME-06 harus mencatat minimal satu sampel.")
    if sum(map(sum, matrix)) != sample_count:
        raise VisualizationInputError("Jumlah confusion matrix ME-06 tidak sama dengan n_samples.")
    class_report = final_metrics["classification_report"]
    if not isinstance(class_report, dict):
        raise VisualizationInputError("classification_report ME-06 harus berupa objek.")
    class_metrics: dict[str, dict[str, float]] = {}
    for label in CLASS_LABELS:
        _required(class_report, {label}, "classification_report ME-06")
        _required(class_report[label], {"precision", "recall", "f1-score"}, label)
        class_metrics[label] = {
            metric: _number(class_report[label][metric], f"{label}.{metric}", maximum=1)
            for metric in ("precision", "recall", "f1-score")
        }

    _required(error_report, {"training_oof", "me06_holdout_aggregate_only"}, "analisis ME-07")
    training = error_report["training_oof"]
    holdout = error_report["me06_holdout_aggregate_only"]
    if not isinstance(training, dict) or not isinstance(holdout, dict):
        raise VisualizationInputError("Scope OOF/holdout ME-07 harus berupa objek.")
    _required(training, {"n_samples", "analysis"}, "training_oof ME-07")
    _required(holdout, {"n_samples"}, "me06_holdout_aggregate_only ME-07")
    training_n = _count(training["n_samples"], "training_oof.n_samples")
    holdout_n = _count(holdout["n_samples"], "holdout.n_samples")
    if training_n < 1 or holdout_n < 1:
        raise VisualizationInputError("Ukuran data OOF dan holdout harus lebih dari nol.")

    directions = {(row["actual"], row["predicted"]): row for row in error_rows}
    if set(directions) != EXPECTED_ERROR_DIRECTIONS or len(error_rows) != 6:
        raise VisualizationInputError("CSV pasangan ME-07 harus memuat enam arah kesalahan unik.")
    for row in error_rows:
        if row["actual"] not in CLASS_LABELS or row["predicted"] not in CLASS_LABELS:
            raise VisualizationInputError("Label pasangan kesalahan ME-07 di luar kontrak kelas.")
        _count(row["training_oof_count"], "training_oof_count")
        _count(row["holdout_aggregate_count"], "holdout_aggregate_count")

    training_analysis = training["analysis"]
    _required(training_analysis, {"directed_errors"}, "analisis OOF ME-07")
    holdout_directions = holdout.get("directed_error_pairs")
    if not isinstance(holdout_directions, list):
        raise VisualizationInputError("directed_error_pairs agregat holdout harus berupa list.")
    expected_oof_counts = {
        (row.get("actual"), row.get("predicted")): _count(row.get("count"), "OOF directed error")
        for row in training_analysis["directed_errors"]
        if isinstance(row, dict)
    }
    expected_holdout_counts = {
        (row.get("actual"), row.get("predicted")): _count(
            row.get("holdout_aggregate_count"), "holdout aggregate error"
        )
        for row in holdout_directions
        if isinstance(row, dict)
    }
    if (
        len(training_analysis["directed_errors"]) != 6
        or set(expected_oof_counts) != EXPECTED_ERROR_DIRECTIONS
    ):
        raise VisualizationInputError("Ringkasan arah error OOF ME-07 tidak lengkap atau duplikat.")
    if len(holdout_directions) != 6 or set(expected_holdout_counts) != EXPECTED_ERROR_DIRECTIONS:
        raise VisualizationInputError("Ringkasan arah error holdout ME-07 tidak lengkap atau duplikat.")
    for direction, row in directions.items():
        if _count(row["training_oof_count"], "training_oof_count") != expected_oof_counts[direction]:
            raise VisualizationInputError(f"Hitungan OOF ME-07 tidak cocok untuk {direction}.")
        if _count(row["holdout_aggregate_count"], "holdout_aggregate_count") != expected_holdout_counts[direction]:
            raise VisualizationInputError(f"Hitungan holdout ME-07 tidak cocok untuk {direction}.")

    profiles: dict[tuple[str, str], dict[str, Any]] = {}
    for row in profile_rows:
        key = (row["group"], row["feature"])
        if row["group"] not in PROFILE_GROUPS:
            continue
        if not isinstance(row["data_scope"], str) or "oof" not in row["data_scope"].lower():
            raise VisualizationInputError(f"Profil ME-07 bukan profil OOF: {key}")
        if row["feature"] not in FEATURE_NAMES or key in profiles:
            raise VisualizationInputError(f"Profil ME-07 duplikat/tidak dikenal: {key}")
        if row["status"] != "available":
            raise VisualizationInputError(f"Profil {key} seharusnya berstatus available untuk grafik.")
        n = _count(row["n"], f"{key}.n")
        q25 = _number(row["q25"], f"{key}.q25")
        median = _number(row["median"], f"{key}.median")
        q75 = _number(row["q75"], f"{key}.q75")
        if not q25 <= median <= q75:
            raise VisualizationInputError(f"Urutan kuartil profil ME-07 tidak valid: {key}")
        profiles[key] = {"n": n, "q25": q25, "median": median, "q75": q75}
    expected_profiles = {
        (group, feature) for group in PROFILE_GROUPS for feature in FEATURE_NAMES
    }
    if set(profiles) != expected_profiles:
        raise VisualizationInputError("Profil ME-07 harus memuat delapan fitur untuk dua grup high.")
    for group in PROFILE_GROUPS:
        counts = {profiles[(group, feature)]["n"] for feature in FEATURE_NAMES}
        if len(counts) != 1:
            raise VisualizationInputError(f"Jumlah sampel profil tidak konsisten untuk {group}.")

    return {
        "cv": cv_rows,
        "improvements": improvement_rows,
        "thresholds": threshold_map,
        "final_metrics": {**final_metrics, "confusion_matrix": matrix, "class_metrics": class_metrics},
        "error_pairs": directions,
        "training_n": training_n,
        "holdout_n": holdout_n,
        "profiles": profiles,
    }


def _save_figure(figure: plt.Figure, output_dir: Path, filename: str) -> Path:
    path = output_dir / filename
    figure.savefig(path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(figure)
    return path


def _plot_cv_comparison(data: dict[str, Any], output_dir: Path) -> Path:
    rows = sorted(data["cv"], key=lambda row: list(MODEL_LABELS).index(row["model"]))
    labels = [MODEL_LABELS[row["model"]] for row in rows]
    figure, axes = plt.subplots(1, 2, figsize=(12, 5.5), sharey=True)
    for axis, metric, title in zip(
        axes,
        ("macro_f1", "recall_tinggi"),
        ("Macro F1", "Recall kelas tinggi"),
        strict=True,
    ):
        means = [_number(row[f"cv_{metric}_mean"], metric, maximum=1) for row in rows]
        deviations = [_number(row[f"cv_{metric}_std"], f"{metric}_std", maximum=1) for row in rows]
        axis.barh(labels, means, xerr=deviations, capsize=4, color="#4776a8", alpha=0.9)
        axis.set_xlim(0, 1)
        axis.set_xlabel("Skor (0–1)")
        axis.set_title(title)
        axis.grid(axis="x", alpha=0.25)
    axes[0].set_ylabel("Kandidat model")
    figure.suptitle("ME-02 — Perbandingan model pada Stratified 5-Fold CV\nGalat menunjukkan SD antar-fold, bukan CI")
    figure.tight_layout()
    return _save_figure(figure, output_dir, OUTPUT_NAMES[0])


def _plot_cv_folds(data: dict[str, Any], output_dir: Path) -> Path:
    rows = sorted(data["cv"], key=lambda row: list(MODEL_LABELS).index(row["model"]))
    figure, axes = plt.subplots(1, 2, figsize=(12, 5.5), sharey=True)
    folds = np.arange(1, 6, dtype=float)
    offsets = np.linspace(-0.18, 0.18, len(rows))
    colors = plt.get_cmap("tab10").colors
    for axis, metric, title in zip(
        axes,
        ("macro_f1", "recall_tinggi"),
        ("Macro F1 per fold", "Recall kelas tinggi per fold"),
        strict=True,
    ):
        for index, row in enumerate(rows):
            values = [
                _number(row[f"fold_{fold}_{metric}"], f"{row['model']}.fold_{fold}.{metric}", maximum=1)
                for fold in range(1, 6)
            ]
            axis.scatter(
                folds + offsets[index],
                values,
                label=MODEL_LABELS[row["model"]],
                color=colors[index],
                s=42,
                zorder=3,
            )
        axis.set_xticks(folds, [f"Fold {fold}" for fold in range(1, 6)])
        axis.set_ylim(0, 1)
        axis.set_ylabel("Skor (0–1)")
        axis.set_title(title)
        axis.grid(axis="y", alpha=0.25)
    axes[0].legend(frameon=False, fontsize=8)
    figure.suptitle("ME-02 — Variasi skor antar-fold\nNomor fold hanya label split, bukan urutan waktu")
    figure.tight_layout()
    return _save_figure(figure, output_dir, OUTPUT_NAMES[1])


def _plot_improvements(data: dict[str, Any], output_dir: Path) -> Path:
    rows = sorted(
        data["improvements"], key=lambda row: list(STRATEGY_LABELS).index(row["strategy"])
    )
    labels = [STRATEGY_LABELS[row["strategy"]] for row in rows]
    figure, axes = plt.subplots(1, 2, figsize=(12, 5.5), sharey=True)
    for axis, metric, title in zip(
        axes,
        ("macro_f1", "recall_tinggi"),
        ("Macro F1", "Recall kelas tinggi"),
        strict=True,
    ):
        means = [_number(row[f"cv_{metric}_mean"], metric, maximum=1) for row in rows]
        deviations = [_number(row[f"cv_{metric}_std"], f"{metric}_std", maximum=1) for row in rows]
        axis.barh(labels, means, xerr=deviations, capsize=4, color="#548c6c", alpha=0.9)
        axis.set_xlim(0, 1)
        axis.set_xlabel("Skor (0–1)")
        axis.set_title(title)
        axis.grid(axis="x", alpha=0.25)
    axes[0].set_ylabel("Strategi")
    figure.suptitle("ME-03 — Strategi Logistic Regression\nGalat menunjukkan SD antar-fold, bukan CI")
    figure.tight_layout()
    return _save_figure(figure, output_dir, OUTPUT_NAMES[2])


def _plot_final_evaluation(data: dict[str, Any], output_dir: Path) -> Path:
    metrics = data["final_metrics"]
    matrix = np.asarray(metrics["confusion_matrix"], dtype=int)
    labels = list(CLASS_LABELS)
    figure, axes = plt.subplots(1, 2, figsize=(11, 5.5), gridspec_kw={"width_ratios": [1, 1.3]})
    image = axes[0].imshow(matrix, cmap="Blues")
    axes[0].set_xticks(range(3), labels)
    axes[0].set_yticks(range(3), labels)
    axes[0].set_xlabel("Prediksi")
    axes[0].set_ylabel("Aktual")
    axes[0].set_title(f"Confusion matrix\nHoldout final (n={metrics['n_samples']})")
    cutoff = matrix.max() / 2 if matrix.size else 0
    for row in range(3):
        for column in range(3):
            color = "white" if matrix[row, column] > cutoff else "black"
            axes[0].text(column, row, str(matrix[row, column]), ha="center", va="center", color=color)
    figure.colorbar(image, ax=axes[0], fraction=0.046, pad=0.04, label="Jumlah sampel")

    positions = np.arange(3)
    width = 0.24
    metric_names = ("precision", "recall", "f1-score")
    metric_labels = ("Precision", "Recall", "F1")
    for index, (metric, label) in enumerate(zip(metric_names, metric_labels, strict=True)):
        values = [metrics["class_metrics"][class_name][metric] for class_name in labels]
        axes[1].bar(positions + (index - 1) * width, values, width, label=label)
    axes[1].set_xticks(positions, labels)
    axes[1].set_ylim(0, 1)
    axes[1].set_ylabel("Skor (0–1)")
    axes[1].set_title("Metrik per kelas")
    axes[1].legend(frameon=False)
    axes[1].grid(axis="y", alpha=0.25)
    figure.suptitle("ME-06 — Evaluasi final tersimpan; satu kali pada holdout")
    figure.tight_layout()
    return _save_figure(figure, output_dir, OUTPUT_NAMES[3])


def _plot_threshold_tradeoff(data: dict[str, Any], output_dir: Path) -> Path:
    thresholds = data["thresholds"]
    values = sorted(thresholds)
    figure, axes = plt.subplots(1, 3, figsize=(14, 4.8), sharex=True, sharey=True)
    series = (
        ("macro_f1", "Macro F1"),
        ("recall_tinggi", "Recall kelas tinggi"),
        ("precision_tinggi", "Precision kelas tinggi"),
    )
    for axis, (metric, title) in zip(axes, series, strict=True):
        axis.scatter(
            values,
            [_number(thresholds[value][metric], metric, maximum=1) for value in values],
            color="#4776a8",
            zorder=3,
        )
        axis.axvline(1.0, color="#555555", linestyle="--", linewidth=1, label="Argmax (1.00)")
        axis.axvline(0.35, color="#c27b35", linestyle=":", linewidth=1.5, label="Eksploratif (0.35)")
        axis.set_xlim(min(values), 1.02)
        axis.set_ylim(0, 1)
        axis.set_xlabel("Threshold p(tinggi)")
        axis.set_title(title)
        axis.grid(alpha=0.25)
    axes[0].set_ylabel("Skor (0–1)")
    axes[-1].legend(frameon=False, fontsize=8, loc="best")
    figure.suptitle(
        "ME-04 — Trade-off threshold pada OOF training\n"
        "0.35 dipilih dan diringkas pada OOF yang sama; hasil bersifat eksploratif"
    )
    figure.tight_layout()
    return _save_figure(figure, output_dir, OUTPUT_NAMES[4])


def _plot_threshold_folds(data: dict[str, Any], output_dir: Path) -> Path:
    thresholds = data["thresholds"]
    selected = (0.35, 0.4, 1.0)
    figure, axes = plt.subplots(1, 2, figsize=(11, 5), sharey=True)
    folds = np.arange(1, 6, dtype=float)
    colors = {0.35: "#c27b35", 0.4: "#548c6c", 1.0: "#4776a8"}
    offsets = {0.35: -0.12, 0.4: 0.0, 1.0: 0.12}
    for axis, metric, title in zip(
        axes,
        ("macro_f1", "recall_tinggi"),
        ("Macro F1 per outer fold", "Recall tinggi per outer fold"),
        strict=True,
    ):
        for threshold in selected:
            fold_rows = thresholds[threshold]["_folds"]
            y = [_number(row[metric], f"threshold {threshold} fold {metric}", maximum=1) for row in fold_rows]
            axis.scatter(
                folds + offsets[threshold],
                y,
                label=f"Threshold {threshold:.2f}",
                color=colors[threshold],
                s=44,
            )
        axis.set_xticks(folds, [f"Fold {fold}" for fold in range(1, 6)])
        axis.set_ylim(0, 1)
        axis.set_title(title)
        axis.grid(axis="y", alpha=0.25)
    axes[0].set_ylabel("Skor (0–1)")
    axes[-1].legend(frameon=False, fontsize=8)
    figure.suptitle("ME-04 — Variasi OOF antar-fold; bukan evaluasi model final")
    figure.tight_layout()
    return _save_figure(figure, output_dir, OUTPUT_NAMES[5])


def _plot_error_pairs(data: dict[str, Any], output_dir: Path) -> Path:
    directions = sorted(EXPECTED_ERROR_DIRECTIONS, key=lambda pair: (CLASS_LABELS.index(pair[0]), CLASS_LABELS.index(pair[1])))
    labels = [f"{actual} → {predicted}" for actual, predicted in directions]
    figure, axes = plt.subplots(1, 2, figsize=(12, 5.8), sharey=True)
    scopes = (
        ("training_oof_count", f"Training OOF nested CV (n={data['training_n']})"),
        ("holdout_aggregate_count", f"Holdout final agregat (n={data['holdout_n']})"),
    )
    for axis, (field, title) in zip(axes, scopes, strict=True):
        counts = [_count(data["error_pairs"][pair][field], field) for pair in directions]
        bars = axis.barh(labels, counts, color="#7d6b9a", alpha=0.9)
        axis.bar_label(bars, padding=3, fmt="%d")
        axis.set_xlabel("Jumlah kesalahan")
        axis.set_title(title)
        axis.grid(axis="x", alpha=0.25)
    axes[0].set_ylabel("Aktual → prediksi")
    figure.suptitle(
        "ME-07 — Pasangan kelas yang tertukar\n"
        "Panel dipisah karena ukuran dan prosedur OOF/holdout berbeda"
    )
    figure.tight_layout()
    return _save_figure(figure, output_dir, OUTPUT_NAMES[6])


def _plot_high_profiles(data: dict[str, Any], output_dir: Path) -> Path:
    profiles = data["profiles"]
    group_counts = {group: profiles[(group, FEATURE_NAMES[0])]["n"] for group in PROFILE_GROUPS}
    figure, axes = plt.subplots(2, 4, figsize=(14, 7.5))
    colors = {"high_correct": "#4776a8", "high_to_medium": "#c27b35"}
    offsets = {"high_correct": 0.12, "high_to_medium": -0.12}
    for axis, feature in zip(axes.flat, FEATURE_NAMES, strict=True):
        for group in PROFILE_GROUPS:
            item = profiles[(group, feature)]
            lower = item["median"] - item["q25"]
            upper = item["q75"] - item["median"]
            axis.errorbar(
                item["median"],
                offsets[group],
                xerr=np.asarray([[lower], [upper]]),
                fmt="o",
                capsize=3,
                color=colors[group],
                label=PROFILE_LABELS[group],
            )
        axis.set_title(feature)
        axis.set_yticks([])
        axis.grid(axis="x", alpha=0.25)
        axis.set_xlabel("Nilai fitur (unit asli)")
    handles, _labels = axes.flat[0].get_legend_handles_labels()
    figure.legend(
        handles,
        [f"{PROFILE_LABELS[group]} (n={group_counts[group]})" for group in PROFILE_GROUPS],
        loc="lower center",
        ncol=2,
        frameon=False,
    )
    figure.suptitle(
        "ME-07 — Profil fitur kasus tinggi pada training OOF\n"
        "Median dan IQR; high→low tidak ditampilkan karena grup kecil disupresi"
    )
    figure.tight_layout(rect=(0, 0.08, 1, 0.92))
    return _save_figure(figure, output_dir, OUTPUT_NAMES[7])


def generate_visualizations(
    experiment_dir: Path = DEFAULT_EXPERIMENT_DIR,
    output_dir: Path = DEFAULT_OUTPUT_DIR,
) -> list[Path]:
    """Validate saved ME summaries and generate report-ready PNG figures.

    The function reads only aggregate/OOF report artifacts and never accesses the
    raw dataset, model artifact, or holdout rows.
    """
    experiment_dir = Path(experiment_dir)
    output_dir = Path(output_dir)
    data = _load_inputs(experiment_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    plotters = (
        _plot_cv_comparison,
        _plot_cv_folds,
        _plot_improvements,
        _plot_final_evaluation,
        _plot_threshold_tradeoff,
        _plot_threshold_folds,
        _plot_error_pairs,
        _plot_high_profiles,
    )
    return [plotter(data, output_dir) for plotter in plotters]


def main() -> int:
    parser = argparse.ArgumentParser(description="Visualisasikan artefak eksperimen Model Engineer.")
    parser.parse_args()
    try:
        outputs = generate_visualizations()
    except (VisualizationInputError, OSError, ValueError) as error:
        parser.exit(2, f"Gagal membuat visualisasi: {error}\n")
    for output in outputs:
        print(f"Dibuat: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
