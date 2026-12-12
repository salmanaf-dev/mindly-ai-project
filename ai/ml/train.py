"""Training-only model selection and fitting utilities (ME-01/ME-02)."""

import hashlib
import json
from pathlib import Path

import pandas as pd
from sklearn.base import clone
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold

from ai.ml.models import candidate_models
from data.generate import validate_dataset
from data.preprocess import split_dataset
from shared.features import CLASS_LABELS, FEATURE_NAMES

DEFAULT_DATASET = Path(__file__).resolve().parents[2] / "data/datasets/raw/kuesioner_stres.csv"
DEFAULT_CV_OUTPUT = Path("reports/model/experiments/hasil_cv.csv")


def cv_strategy():
    """Use the agreed reproducible five-fold stratified split on training rows only."""
    return StratifiedKFold(n_splits=5, shuffle=True, random_state=42)


def scorers():
    """Named sklearn scorers retained for compatible future search workflows."""
    from sklearn.metrics import make_scorer

    return {
        "macro_f1": "f1_macro",
        "recall_tinggi": make_scorer(
            recall_score, labels=["tinggi"], average="macro", zero_division=0
        ),
    }


def _validate_training_inputs(x_train, y_train):
    if not isinstance(x_train, pd.DataFrame):
        raise ValueError("x_train harus berupa DataFrame dengan urutan fitur kontrak.")
    if tuple(x_train.columns) != FEATURE_NAMES:
        raise ValueError("Kolom x_train harus mengikuti urutan FEATURE_NAMES.")
    if len(x_train) != len(y_train) or len(x_train) == 0:
        raise ValueError("x_train dan y_train harus memiliki panjang yang sama dan tidak kosong.")
    if set(pd.Series(y_train).unique()) != set(CLASS_LABELS):
        raise ValueError("y_train harus memuat tepat tiga kelas kontrak.")
    if pd.Series(y_train).value_counts().min() < cv_strategy().n_splits:
        raise ValueError("Setiap kelas memerlukan minimal lima sampel untuk Stratified 5-Fold CV.")


def training_data_fingerprint(x_train, y_train):
    """Hash ordered training features, labels, columns, and source row indices."""
    if not isinstance(x_train, pd.DataFrame) or tuple(x_train.columns) != FEATURE_NAMES:
        raise ValueError("Fingerprint memerlukan DataFrame dalam urutan fitur kontrak.")
    labels = pd.Series(y_train, index=x_train.index, name="risiko_stres")
    frame = x_train.copy()
    frame["risiko_stres"] = labels

    def to_python(value):
        return value.item() if hasattr(value, "item") else value

    payload = {
        "columns": [*FEATURE_NAMES, "risiko_stres"],
        "row_indices": [to_python(index) for index in frame.index],
        "rows": [
            [to_python(value) for value in row] for row in frame.itertuples(index=False, name=None)
        ],
    }
    canonical = json.dumps(payload, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def train_selected(model, x_train, y_train):
    """Fit the chosen estimator on training data; this function accepts no test data."""
    _validate_training_inputs(x_train, y_train)
    model.fit(x_train, y_train)
    return model


def _scores(y_true, y_pred, probabilities, probability_classes):
    report = classification_report(
        y_true,
        y_pred,
        labels=list(CLASS_LABELS),
        output_dict=True,
        zero_division=0,
    )
    matrix = confusion_matrix(y_true, y_pred, labels=list(CLASS_LABELS))
    result = {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "macro_precision": float(
            precision_score(
                y_true, y_pred, labels=list(CLASS_LABELS), average="macro", zero_division=0
            )
        ),
        "macro_recall": float(
            recall_score(
                y_true, y_pred, labels=list(CLASS_LABELS), average="macro", zero_division=0
            )
        ),
        "macro_f1": float(
            f1_score(y_true, y_pred, labels=list(CLASS_LABELS), average="macro", zero_division=0)
        ),
        "recall_tinggi": float(report["tinggi"]["recall"]),
        "precision_tinggi": float(report["tinggi"]["precision"]),
        "f1_tinggi": float(report["tinggi"]["f1-score"]),
        "per_class": {
            label: {
                "precision": float(report[label]["precision"]),
                "recall": float(report[label]["recall"]),
                "f1": float(report[label]["f1-score"]),
                "support": int(report[label]["support"]),
            }
            for label in CLASS_LABELS
        },
        "confusion_matrix": matrix.tolist(),
        "tinggi_as_rendah": int(matrix[CLASS_LABELS.index("tinggi")][CLASS_LABELS.index("rendah")]),
    }
    if probabilities is not None:
        try:
            result["roc_auc_ovr_macro"] = float(
                roc_auc_score(
                    y_true,
                    pd.DataFrame(probabilities, columns=probability_classes).loc[
                        :, list(CLASS_LABELS)
                    ],
                    labels=list(CLASS_LABELS),
                    multi_class="ovr",
                    average="macro",
                )
            )
        except ValueError:
            result["roc_auc_ovr_macro"] = None
    else:
        result["roc_auc_ovr_macro"] = None
    return result


def _fit_diagnosis(train_macro_f1, validation_macro_f1):
    gap = train_macro_f1 - validation_macro_f1
    if train_macro_f1 < 0.60 and validation_macro_f1 < 0.60:
        diagnosis = "indikasi_underfit"
    elif gap >= 0.10:
        diagnosis = "indikasi_overfit"
    else:
        diagnosis = "gap_terkendali; tetap validasi pada data baru"
    return diagnosis, float(gap)


def compare_models(
    x_train,
    y_train,
    output=DEFAULT_CV_OUTPUT,
    oof_output=None,
):
    """Compare the four factories with five-fold CV using training rows only.

    Saves mean/std fold metrics to CSV and out-of-fold metrics plus the explicitly
    ordered 3x3 confusion matrices to JSON. No held-out test rows are accepted.
    Returns a DataFrame with one summary row per candidate.
    """
    _validate_training_inputs(x_train, y_train)
    y_train = pd.Series(y_train, index=x_train.index, name="risiko_stres")
    folds = list(cv_strategy().split(x_train, y_train))
    summaries = []
    oof_results = {
        "evaluation": "training-only out-of-fold predictions; no held-out test data",
        "class_order": list(CLASS_LABELS),
        "folds": len(folds),
        "models": {},
    }

    for name, factory_model in candidate_models().items():
        oof_predictions = pd.Series(index=x_train.index, dtype=object)
        oof_probabilities = pd.DataFrame(
            index=x_train.index, columns=list(CLASS_LABELS), dtype=float
        )
        train_fold_metrics = []
        validation_fold_metrics = []
        fold_metrics = []

        for train_indices, validation_indices in folds:
            model = clone(factory_model)
            x_fold_train = x_train.iloc[train_indices]
            y_fold_train = y_train.iloc[train_indices]
            x_fold_valid = x_train.iloc[validation_indices]
            y_fold_valid = y_train.iloc[validation_indices]
            model.fit(x_fold_train, y_fold_train)

            train_pred = model.predict(x_fold_train)
            valid_pred = model.predict(x_fold_valid)
            train_fold_metrics.append(
                f1_score(
                    y_fold_train,
                    train_pred,
                    labels=list(CLASS_LABELS),
                    average="macro",
                    zero_division=0,
                )
            )
            validation_fold_metrics.append(
                f1_score(
                    y_fold_valid,
                    valid_pred,
                    labels=list(CLASS_LABELS),
                    average="macro",
                    zero_division=0,
                )
            )
            oof_predictions.iloc[validation_indices] = valid_pred

            valid_probability_matrix = None
            valid_probability_classes = list(CLASS_LABELS)
            if hasattr(model, "predict_proba"):
                valid_probability_matrix = model.predict_proba(x_fold_valid)
                valid_probability_classes = list(model.classes_)
                for column_index, label in enumerate(model.classes_):
                    oof_probabilities.iloc[
                        validation_indices, oof_probabilities.columns.get_loc(label)
                    ] = valid_probability_matrix[:, column_index]
            fold_metrics.append(
                _scores(
                    y_fold_valid,
                    valid_pred,
                    valid_probability_matrix,
                    valid_probability_classes,
                )
            )

        oof_metrics = _scores(
            y_train,
            oof_predictions,
            oof_probabilities.to_numpy() if oof_probabilities.notna().all().all() else None,
            list(oof_probabilities.columns),
        )
        train_mean = float(pd.Series(train_fold_metrics).mean())
        validation_mean = float(pd.Series(validation_fold_metrics).mean())
        diagnosis, fit_gap = _fit_diagnosis(train_mean, validation_mean)
        row = {
            "model": name,
            "cv_macro_f1_mean": validation_mean,
            "cv_macro_f1_std": float(pd.Series(validation_fold_metrics).std(ddof=1)),
            "cv_recall_tinggi_mean": float(
                pd.Series([metrics["recall_tinggi"] for metrics in fold_metrics]).mean()
            ),
            "cv_recall_tinggi_std": float(
                pd.Series([metrics["recall_tinggi"] for metrics in fold_metrics]).std(ddof=1)
            ),
            "cv_recall_tinggi_oof": oof_metrics["recall_tinggi"],
            "cv_macro_precision_oof": oof_metrics["macro_precision"],
            "cv_macro_recall_oof": oof_metrics["macro_recall"],
            "cv_macro_f1_oof": oof_metrics["macro_f1"],
            "cv_precision_tinggi_oof": oof_metrics["precision_tinggi"],
            "cv_f1_tinggi_oof": oof_metrics["f1_tinggi"],
            "cv_roc_auc_ovr_macro_oof": oof_metrics["roc_auc_ovr_macro"],
            "train_macro_f1_mean": train_mean,
            "train_valid_macro_f1_gap": fit_gap,
            "fitting_diagnosis": diagnosis,
            "tinggi_as_rendah_oof": oof_metrics["tinggi_as_rendah"],
        }
        for fold_index, metrics in enumerate(fold_metrics, start=1):
            row[f"fold_{fold_index}_macro_f1"] = metrics["macro_f1"]
            row[f"fold_{fold_index}_macro_precision"] = metrics["macro_precision"]
            row[f"fold_{fold_index}_macro_recall"] = metrics["macro_recall"]
            row[f"fold_{fold_index}_recall_tinggi"] = metrics["recall_tinggi"]
            row[f"fold_{fold_index}_precision_tinggi"] = metrics["precision_tinggi"]
            row[f"fold_{fold_index}_f1_tinggi"] = metrics["f1_tinggi"]
            row[f"fold_{fold_index}_roc_auc_ovr_macro"] = metrics["roc_auc_ovr_macro"]
        summaries.append(row)
        oof_results["models"][name] = oof_metrics

    results = pd.DataFrame(summaries)
    output_path = Path(output) if output is not None else None
    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        results.to_csv(output_path, index=False)
        if oof_output is None:
            oof_output = output_path.with_name("hasil_cv_oof.json")
    if oof_output is not None:
        oof_path = Path(oof_output)
        oof_path.parent.mkdir(parents=True, exist_ok=True)
        oof_path.write_text(json.dumps(oof_results, indent=2), encoding="utf-8")
    return results


def run_training(dataset_path=DEFAULT_DATASET, output=DEFAULT_CV_OUTPUT):
    """Split the validated dataset, compare on train only, then fit CV winner on train.

    The held-out 20% is intentionally neither returned nor evaluated here. It remains
    available for the separate, one-time final evaluation task after selection freezes.
    """
    dataset = validate_dataset(pd.read_csv(dataset_path))
    x_train, _x_test, y_train, _y_test = split_dataset(dataset)
    results = compare_models(x_train, y_train, output=output)
    selected_name = results.sort_values(
        ["cv_macro_f1_mean", "cv_recall_tinggi_oof"], ascending=False
    ).iloc[0]["model"]
    selected_model = train_selected(candidate_models()[selected_name], x_train, y_train)
    split_info = {
        "experiment_id": "ME-01-ME-02-2026-12-06",
        "dataset_rows": int(len(dataset)),
        "training_rows": int(len(x_train)),
        "held_out_rows_sealed": int(len(dataset) - len(x_train)),
        "stratified_test_size": 0.2,
        "split_random_state": 42,
        "selected_by": "training-only mean Stratified 5-Fold CV Macro F1, tie-break OOF recall_tinggi",
        "dataset_type": "synthetic",
        "training_features": list(FEATURE_NAMES),
        "training_data_sha256": training_data_fingerprint(x_train, y_train),
        "class_order": list(CLASS_LABELS),
        "cv_folds": cv_strategy().n_splits,
        "cv_random_state": cv_strategy().random_state,
        "held_out_usage": "sealed; excluded from model selection, fitting, tuning, and threshold selection",
        "selected_model": selected_name,
    }
    output_path = Path(output) if output is not None else None
    if output_path is not None:
        run_metadata_path = output_path.with_name("hasil_cv_run.json")
        run_metadata_path.parent.mkdir(parents=True, exist_ok=True)
        run_metadata_path.write_text(json.dumps(split_info, indent=2), encoding="utf-8")
    return selected_name, selected_model, results, split_info


if __name__ == "__main__":
    selected_name, _selected_model, results, split_info = run_training()
    print(results.to_string(index=False))
    print(f"\nModel sementara terpilih dari CV latih: {selected_name}")
    print(f"Split: {json.dumps(split_info, sort_keys=True)}")
