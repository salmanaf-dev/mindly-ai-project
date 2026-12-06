import json
from pathlib import Path

import pandas as pd
from sklearn.base import clone
from sklearn.metrics import confusion_matrix, f1_score

from ai.ml.models import candidate_models
from ai.ml.train import (
    DEFAULT_CV_OUTPUT,
    _scores,
    _validate_training_inputs,
    cv_strategy,
    training_data_fingerprint,
)
from shared.features import CLASS_LABELS, FEATURE_NAMES

DEFAULT_IMPROVEMENT_OUTPUT = Path("reports/model/experiments/hasil_perbaikan.csv")
DEFAULT_BASELINE_OOF = DEFAULT_CV_OUTPUT.with_name("hasil_cv_oof.json")
DEFAULT_BASELINE_RUN = DEFAULT_CV_OUTPUT.with_name("hasil_cv_run.json")
PARAMETER_GRID = {"logisticregression__C": [0.1, 0.5, 1.0, 2.0, 5.0]}
THRESHOLD_GRID = tuple([1.0, *[round(value / 100, 2) for value in range(95, 19, -5)]])


def grid_search(model, parameter_grid):
    """Unfitted train-only search; caller supplies reviewed class_weight/parameter grid."""
    from sklearn.model_selection import GridSearchCV

    return GridSearchCV(
        model,
        parameter_grid,
        scoring="f1_macro",
        cv=cv_strategy(),
        refit=True,
        return_train_score=True,
    )


def _load_baseline(x_train, y_train, baseline_csv, baseline_oof, baseline_run):
    run_info = json.loads(Path(baseline_run).read_text(encoding="utf-8"))
    oof_report = json.loads(Path(baseline_oof).read_text(encoding="utf-8"))
    rows = pd.read_csv(baseline_csv)
    baseline_rows = rows.loc[rows["model"] == "LogReg"]
    if len(baseline_rows) != 1:
        raise ValueError("Hasil ME-02 harus memuat tepat satu baris baseline LogReg.")
    expected_metadata = {
        "experiment_id": "ME-01-ME-02-2026-12-06",
        "training_rows": len(x_train),
        "cv_folds": cv_strategy().n_splits,
        "cv_random_state": cv_strategy().random_state,
        "split_random_state": 42,
        "stratified_test_size": 0.2,
        "training_features": list(FEATURE_NAMES),
        "class_order": list(CLASS_LABELS),
        "dataset_type": "synthetic",
    }
    if any(run_info.get(key) != value for key, value in expected_metadata.items()):
        raise ValueError("Konfigurasi split/CV baseline ME-02 tidak cocok dengan data training.")
    if run_info.get("dataset_rows") != len(x_train) + run_info.get("held_out_rows_sealed", 0):
        raise ValueError("Ukuran dataset/split baseline ME-02 tidak konsisten.")
    fingerprint = run_info.get("training_data_sha256")
    if not isinstance(fingerprint, str) or len(fingerprint) != 64:
        raise ValueError("Fingerprint data training tidak tersedia pada metadata baseline ME-02.")
    if fingerprint != training_data_fingerprint(x_train, y_train):
        raise ValueError("Fingerprint data training berbeda dari baseline ME-02.")
    baseline_metrics = oof_report.get("models", {}).get("LogReg")
    if not baseline_metrics:
        raise ValueError("Laporan OOF ME-02 tidak memuat metrik LogReg.")
    observed_support = pd.Series(y_train).value_counts().to_dict()
    saved_support = {
        label: baseline_metrics["per_class"][label]["support"] for label in CLASS_LABELS
    }
    if observed_support != saved_support:
        raise ValueError("Distribusi kelas training berbeda dari baseline ME-02.")
    return baseline_rows.iloc[0], baseline_metrics, run_info


def _summary_row(name, description, fold_metrics, oof_metrics, train_fold_f1, params=None):
    macro_f1 = [metric["macro_f1"] for metric in fold_metrics]
    high_recall = [metric["recall_tinggi"] for metric in fold_metrics]
    row = {
        "strategy": name,
        "description": description,
        "cv_macro_f1_mean": float(pd.Series(macro_f1).mean()),
        "cv_macro_f1_std": float(pd.Series(macro_f1).std(ddof=1)),
        "cv_recall_tinggi_mean": float(pd.Series(high_recall).mean()),
        "cv_recall_tinggi_std": float(pd.Series(high_recall).std(ddof=1)),
        "cv_macro_f1_oof": oof_metrics["macro_f1"],
        "cv_macro_precision_oof": oof_metrics["macro_precision"],
        "cv_macro_recall_oof": oof_metrics["macro_recall"],
        "cv_recall_tinggi_oof": oof_metrics["recall_tinggi"],
        "cv_precision_tinggi_oof": oof_metrics["precision_tinggi"],
        "cv_f1_tinggi_oof": oof_metrics["f1_tinggi"],
        "cv_roc_auc_ovr_macro_oof": oof_metrics["roc_auc_ovr_macro"],
        "tinggi_as_rendah_oof": oof_metrics["tinggi_as_rendah"],
        "train_macro_f1_mean": float(pd.Series(train_fold_f1).mean()) if train_fold_f1 else None,
        "train_valid_macro_f1_gap": (
            float(pd.Series(train_fold_f1).mean() - pd.Series(macro_f1).mean())
            if train_fold_f1
            else None
        ),
        "parameters_by_fold": json.dumps(params or [], sort_keys=True),
    }
    for index, metrics in enumerate(fold_metrics, start=1):
        row[f"fold_{index}_macro_f1"] = metrics["macro_f1"]
        row[f"fold_{index}_recall_tinggi"] = metrics["recall_tinggi"]
        row[f"fold_{index}_precision_tinggi"] = metrics["precision_tinggi"]
        row[f"fold_{index}_f1_tinggi"] = metrics["f1_tinggi"]
        row[f"fold_{index}_tinggi_as_rendah"] = metrics["tinggi_as_rendah"]
    return row


def _evaluate_strategy(name, description, estimator_factory, x_train, y_train):
    folds = list(cv_strategy().split(x_train, y_train))
    y_train = pd.Series(y_train, index=x_train.index, name="risiko_stres")
    predictions = pd.Series(index=x_train.index, dtype=object)
    probabilities = pd.DataFrame(index=x_train.index, columns=list(CLASS_LABELS), dtype=float)
    fold_metrics = []
    train_fold_f1 = []
    parameters = []

    for train_indices, validation_indices in folds:
        x_fold_train = x_train.iloc[train_indices]
        y_fold_train = y_train.iloc[train_indices]
        x_fold_valid = x_train.iloc[validation_indices]
        y_fold_valid = y_train.iloc[validation_indices]
        model, selected_params = estimator_factory(x_fold_train, y_fold_train)
        valid_pred = model.predict(x_fold_valid)
        predictions.iloc[validation_indices] = valid_pred
        valid_probabilities = model.predict_proba(x_fold_valid)
        for column_index, label in enumerate(model.classes_):
            probabilities.iloc[validation_indices, probabilities.columns.get_loc(label)] = (
                valid_probabilities[:, column_index]
            )
        train_fold_f1.append(
            f1_score(
                y_fold_train,
                model.predict(x_fold_train),
                labels=list(CLASS_LABELS),
                average="macro",
                zero_division=0,
            )
        )
        fold_metrics.append(
            _scores(y_fold_valid, valid_pred, valid_probabilities, list(model.classes_))
        )
        parameters.append(selected_params)

    oof_metrics = _scores(
        y_train,
        predictions,
        probabilities.to_numpy(),
        list(probabilities.columns),
    )
    return (
        _summary_row(name, description, fold_metrics, oof_metrics, train_fold_f1, parameters),
        oof_metrics,
    )


def compare_improvements(
    x_train,
    y_train,
    output=DEFAULT_IMPROVEMENT_OUTPUT,
    baseline_csv=DEFAULT_CV_OUTPUT,
    baseline_oof=DEFAULT_BASELINE_OOF,
    baseline_run=DEFAULT_BASELINE_RUN,
):
    """Compare class-weight alternatives and nested-CV tuning against the ME-02 baseline.

    Hyperparameter search runs only inside each outer training fold. The corresponding
    validation fold is untouched until scoring, and the held-out dataset split is never
    accepted by this function. The prior baseline artifacts are reused, not retrained.
    """
    _validate_training_inputs(x_train, y_train)
    baseline_row, baseline_metrics, baseline_run_info = _load_baseline(
        x_train, y_train, baseline_csv, baseline_oof, baseline_run
    )
    rows = []
    oof_results = {
        "evaluation": "training-only outer 5-fold OOF; hyperparameter search is nested within each training fold",
        "class_order": list(CLASS_LABELS),
        "folds": cv_strategy().n_splits,
        "strategies": {},
    }

    baseline_folds = []
    for index in range(1, cv_strategy().n_splits + 1):
        fold_error_count = baseline_row.get(f"fold_{index}_tinggi_as_rendah")
        baseline_folds.append(
            {
                "macro_f1": float(baseline_row[f"fold_{index}_macro_f1"]),
                "recall_tinggi": float(baseline_row[f"fold_{index}_recall_tinggi"]),
                "precision_tinggi": float(baseline_row[f"fold_{index}_precision_tinggi"]),
                "f1_tinggi": float(baseline_row[f"fold_{index}_f1_tinggi"]),
                "tinggi_as_rendah": (int(fold_error_count) if pd.notna(fold_error_count) else None),
            }
        )
    baseline_summary = {
        "strategy": "LogReg_initial",
        "description": "class_weight=balanced, C=1.0; reused from ME-02 same folds",
        "cv_macro_f1_mean": float(baseline_row["cv_macro_f1_mean"]),
        "cv_macro_f1_std": float(baseline_row["cv_macro_f1_std"]),
        "cv_recall_tinggi_mean": float(baseline_row["cv_recall_tinggi_mean"]),
        "cv_recall_tinggi_std": float(baseline_row["cv_recall_tinggi_std"]),
        "cv_macro_f1_oof": baseline_metrics["macro_f1"],
        "cv_macro_precision_oof": baseline_metrics["macro_precision"],
        "cv_macro_recall_oof": baseline_metrics["macro_recall"],
        "cv_recall_tinggi_oof": baseline_metrics["recall_tinggi"],
        "cv_precision_tinggi_oof": baseline_metrics["precision_tinggi"],
        "cv_f1_tinggi_oof": baseline_metrics["f1_tinggi"],
        "cv_roc_auc_ovr_macro_oof": baseline_metrics["roc_auc_ovr_macro"],
        "tinggi_as_rendah_oof": baseline_metrics["tinggi_as_rendah"],
        "train_macro_f1_mean": float(baseline_row["train_macro_f1_mean"]),
        "train_valid_macro_f1_gap": float(baseline_row["train_valid_macro_f1_gap"]),
        "parameters_by_fold": "factory default",
    }
    for index, metrics in enumerate(baseline_folds, start=1):
        for metric_name, value in metrics.items():
            baseline_summary[f"fold_{index}_{metric_name}"] = value
    rows.append(baseline_summary)
    oof_results["strategies"]["LogReg_initial"] = baseline_metrics

    base_model = candidate_models()["LogReg"]
    class_weight_variants = (
        (
            "class_weight_none",
            None,
            "class_weight=None; default C=1.0",
        ),
        (
            "class_weight_high_2",
            {"rendah": 1.0, "sedang": 1.0, "tinggi": 2.0},
            "class_weight emphasizes tinggi (2.0); other classes 1.0; default C=1.0",
        ),
    )
    for strategy_name, weights, description in class_weight_variants:

        def fit_weighted(x_fold_train, y_fold_train, weight=weights):
            model = clone(base_model).set_params(logisticregression__class_weight=weight)
            model.fit(x_fold_train, y_fold_train)
            return model, {"class_weight": weight}

        row, metrics = _evaluate_strategy(
            strategy_name, description, fit_weighted, x_train, y_train
        )
        rows.append(row)
        oof_results["strategies"][strategy_name] = metrics

    def fit_tuned(x_fold_train, y_fold_train):
        search = grid_search(clone(base_model), PARAMETER_GRID)
        search.fit(x_fold_train, y_fold_train)
        return search.best_estimator_, {
            "best_params": search.best_params_,
            "inner_best_macro_f1": float(search.best_score_),
        }

    tuned_row, tuned_metrics = _evaluate_strategy(
        "grid_search_C",
        "nested GridSearchCV on logisticregression__C; class_weight=balanced",
        fit_tuned,
        x_train,
        y_train,
    )
    rows.append(tuned_row)
    oof_results["strategies"]["grid_search_C"] = tuned_metrics

    results = pd.DataFrame(rows)
    improvement_rows = results.loc[results["strategy"] != "LogReg_initial"]
    best = improvement_rows.sort_values(
        ["cv_macro_f1_mean", "cv_recall_tinggi_mean"], ascending=False
    ).iloc[0]
    run_info = {
        "experiment_id": "ME-03-2026-12-06",
        "training_rows": int(len(x_train)),
        "cv_folds": cv_strategy().n_splits,
        "cv_random_state": cv_strategy().random_state,
        "primary_metric": "macro_f1",
        "supporting_metric": "recall_tinggi",
        "baseline_source": str(Path(baseline_csv)),
        "baseline_reused_without_refit": True,
        "baseline_training_data_sha256": baseline_run_info["training_data_sha256"],
        "grid_search": {
            "strategy": "nested 5-fold GridSearchCV within each outer training fold",
            "scoring": "f1_macro",
            "parameter_grid": PARAMETER_GRID,
            "class_weight": "balanced",
        },
        "held_out_usage": "excluded from strategy comparison and hyperparameter selection",
        "best_improvement_by_macro_f1_then_recall_tinggi": str(best["strategy"]),
    }
    oof_results["run"] = run_info

    output_path = Path(output) if output is not None else None
    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        results.to_csv(output_path, index=False)
        oof_path = output_path.with_name("hasil_perbaikan_oof.json")
        oof_path.write_text(json.dumps(oof_results, indent=2), encoding="utf-8")
        run_path = output_path.with_name("hasil_perbaikan_run.json")
        run_path.write_text(json.dumps(run_info, indent=2), encoding="utf-8")
    return results


def _threshold_predictions(probabilities, class_order, threshold):
    """Match ai/ml/predict.py: promote tinggi at >= threshold, else use argmax."""
    high_column = class_order.index("tinggi")
    predictions = []
    for row in probabilities:
        if row[high_column] >= threshold:
            predictions.append("tinggi")
        else:
            predictions.append(class_order[int(row.argmax())])
    return predictions


def select_high_risk_threshold(y_train, oof_probabilities, class_labels, folds=None):
    """Evaluate fixed thresholds on training OOF probabilities and select transparently.

    Selection uses Macro F1 among thresholds with high-risk recall >= .80; ties prefer
    high-risk precision, then the larger threshold. If none qualifies, retain argmax.
    The returned selection is exploratory because the same OOF rows are used to select
    and summarize the threshold. No holdout data is accepted by this function.
    """
    labels = list(class_labels)
    if len(labels) != 3 or set(labels) != set(CLASS_LABELS):
        raise ValueError("class_labels harus memetakan tiga kelas kontrak secara eksplisit.")
    probabilities = pd.DataFrame(oof_probabilities)
    if probabilities.shape != (len(y_train), 3):
        raise ValueError("OOF probabilities harus memiliki satu baris dan tiga kelas per sampel.")
    if probabilities.isna().any().any():
        raise ValueError("OOF probabilities mengandung nilai yang tidak tersedia.")
    # Input matrix columns are ordered by class_labels; reorder to the contract order.
    probability_values = probabilities.to_numpy(dtype=float)
    if not ((probability_values >= 0) & (probability_values <= 1)).all():
        raise ValueError("OOF probabilities harus berada pada rentang [0, 1].")
    if (
        not pd.Series(probability_values.sum(axis=1))
        .map(lambda value: abs(value - 1) <= 1e-6)
        .all()
    ):
        raise ValueError("Jumlah probabilitas setiap baris OOF harus satu.")
    column_order = [labels.index(label) for label in CLASS_LABELS]
    probability_values = probability_values[:, column_order]
    y_values = pd.Series(y_train).to_numpy()
    if len(y_values) == 0 or not set(y_values).issubset(CLASS_LABELS):
        raise ValueError("y_train harus berisi label kontrak.")
    fold_values = None if folds is None else pd.Series(folds).to_numpy()
    if fold_values is not None and len(fold_values) != len(y_values):
        raise ValueError("folds harus memiliki satu nilai per baris OOF.")

    rows = []
    for threshold in THRESHOLD_GRID:
        predicted = _threshold_predictions(probability_values, list(CLASS_LABELS), threshold)
        metrics = _scores(y_values, predicted, probability_values, list(CLASS_LABELS))
        matrix = confusion_matrix(y_values, predicted, labels=list(CLASS_LABELS))
        row = {
            "threshold": threshold,
            "strategy": "argmax_baseline" if threshold == 1.0 else "high_promotion",
            "macro_f1": metrics["macro_f1"],
            "macro_precision": metrics["macro_precision"],
            "macro_recall": metrics["macro_recall"],
            "recall_tinggi": metrics["recall_tinggi"],
            "precision_tinggi": metrics["precision_tinggi"],
            "f1_tinggi": metrics["f1_tinggi"],
            "tinggi_as_rendah": metrics["tinggi_as_rendah"],
            "tinggi_as_sedang": int(matrix[2, 1]),
            "false_positive_tinggi_rendah": int(matrix[0, 2]),
            "false_positive_tinggi_sedang": int(matrix[1, 2]),
            "predicted_tinggi": int(sum(label == "tinggi" for label in predicted)),
            "prediction_distribution": {
                label: int(sum(prediction == label for prediction in predicted))
                for label in CLASS_LABELS
            },
            "confusion_matrix": matrix.tolist(),
            "per_fold": [],
        }
        if fold_values is not None:
            for fold in sorted(pd.unique(fold_values)):
                mask = fold_values == fold
                fold_metrics = _scores(
                    y_values[mask],
                    [predicted[index] for index, selected in enumerate(mask) if selected],
                    probability_values[mask],
                    list(CLASS_LABELS),
                )
                fold_matrix = confusion_matrix(
                    y_values[mask],
                    [predicted[index] for index, selected in enumerate(mask) if selected],
                    labels=list(CLASS_LABELS),
                )
                row["per_fold"].append(
                    {
                        "fold": int(fold),
                        "macro_f1": fold_metrics["macro_f1"],
                        "recall_tinggi": fold_metrics["recall_tinggi"],
                        "precision_tinggi": fold_metrics["precision_tinggi"],
                        "f1_tinggi": fold_metrics["f1_tinggi"],
                        "tinggi_as_rendah": int(fold_matrix[2, 0]),
                        "tinggi_as_sedang": int(fold_matrix[2, 1]),
                        "predicted_tinggi": int(
                            sum(
                                prediction == "tinggi"
                                for index, prediction in enumerate(predicted)
                                if mask[index]
                            )
                        ),
                    }
                )
        rows.append(row)

    eligible = [row for row in rows if row["recall_tinggi"] >= 0.80]
    selected = (
        max(
            eligible,
            key=lambda row: (row["macro_f1"], row["precision_tinggi"], row["threshold"]),
        )
        if eligible
        else rows[0]
    )
    return {
        "selected_threshold": selected["threshold"],
        "selection_rule": (
            "max Macro F1 among thresholds with recall_tinggi >= 0.80; tie-break by "
            "precision_tinggi then larger threshold; otherwise retain argmax threshold 1.0"
        ),
        "target_recall_met": bool(eligible),
        "selected_strategy": selected["strategy"],
        "rows": rows,
    }


def generate_threshold_oof(x_train, y_train):
    """Generate one nested-CV probability prediction per training row; accepts no holdout."""
    _validate_training_inputs(x_train, y_train)
    y_train = pd.Series(y_train, index=x_train.index, name="risiko_stres")
    base_model = candidate_models()["LogReg"]
    probabilities = pd.DataFrame(index=x_train.index, columns=list(CLASS_LABELS), dtype=float)
    fold_ids = pd.Series(index=x_train.index, dtype="int64")
    selected_c = pd.Series(index=x_train.index, dtype=float)
    folds = list(cv_strategy().split(x_train, y_train))
    for fold_number, (train_indices, validation_indices) in enumerate(folds, start=1):
        x_fold_train, y_fold_train = x_train.iloc[train_indices], y_train.iloc[train_indices]
        x_fold_valid = x_train.iloc[validation_indices]
        search = grid_search(clone(base_model), PARAMETER_GRID)
        search.fit(x_fold_train, y_fold_train)
        model = search.best_estimator_
        fold_probabilities = model.predict_proba(x_fold_valid)
        for column_index, label in enumerate(model.classes_):
            probabilities.iloc[validation_indices, probabilities.columns.get_loc(label)] = (
                fold_probabilities[:, column_index]
            )
        fold_ids.iloc[validation_indices] = fold_number
        selected_c.iloc[validation_indices] = search.best_params_["logisticregression__C"]
    if probabilities.isna().any().any() or fold_ids.isna().any() or selected_c.isna().any():
        raise RuntimeError(
            "OOF belum menghasilkan tepat satu probabilitas untuk setiap baris training."
        )
    rows = pd.DataFrame(
        {
            "source_row_index": list(x_train.index),
            "outer_fold": fold_ids.to_numpy(),
            "y_true": y_train.to_numpy(),
            "p_rendah": probabilities["rendah"].to_numpy(),
            "p_sedang": probabilities["sedang"].to_numpy(),
            "p_tinggi": probabilities["tinggi"].to_numpy(),
            "selected_C": selected_c.to_numpy(),
        }
    )
    if rows["source_row_index"].duplicated().any() or len(rows) != len(x_train):
        raise RuntimeError("Indeks OOF hilang atau terduplikasi.")
    return rows


def run_threshold_analysis(x_train, y_train, output=DEFAULT_IMPROVEMENT_OUTPUT):
    """Run ME-04 on training OOF only, writing new ME-04-specific reports."""
    _validate_training_inputs(x_train, y_train)
    oof = generate_threshold_oof(x_train, y_train)
    threshold_result = select_high_risk_threshold(
        oof["y_true"],
        oof[["p_rendah", "p_sedang", "p_tinggi"]],
        ["rendah", "sedang", "tinggi"],
        oof["outer_fold"],
    )
    comparison = pd.DataFrame(
        [
            {
                key: value
                for key, value in row.items()
                if key not in ("confusion_matrix", "per_fold", "prediction_distribution")
            }
            | {
                "prediction_distribution": json.dumps(
                    row["prediction_distribution"], sort_keys=True
                ),
                "confusion_matrix": json.dumps(row["confusion_matrix"]),
                "per_fold": json.dumps(row["per_fold"], sort_keys=True),
            }
            for row in threshold_result["rows"]
        ]
    )
    run_info = {
        "experiment_id": "ME-04-2026-12-06",
        "method": "nested outer Stratified 5-Fold OOF; inner Stratified 5-Fold GridSearchCV for C on outer training rows",
        "training_rows": int(len(x_train)),
        "training_data_sha256": training_data_fingerprint(x_train, y_train),
        "dataset_type": "synthetic",
        "split_random_state": 42,
        "stratified_test_size": 0.2,
        "cv_folds": cv_strategy().n_splits,
        "cv_random_state": cv_strategy().random_state,
        "parameter_grid": PARAMETER_GRID,
        "class_weight": "balanced",
        "selected_model_strategy": "ME-03 nested GridSearchCV Logistic Regression; C selected independently within each outer training fold",
        "class_order": list(CLASS_LABELS),
        "threshold_rule": "p_tinggi >= threshold promotes tinggi; otherwise argmax over all classes",
        "threshold_candidates": list(THRESHOLD_GRID),
        "selection": {key: value for key, value in threshold_result.items() if key != "rows"},
        "recall_tinggi_target": 0.80,
        "selection_bias": "exploratory: thresholds selected and summarized on the same training OOF rows; not a generalization estimate",
        "held_out_usage": "excluded; no holdout rows supplied to ME-04 functions",
    }
    output_path = Path(output) if output is not None else None
    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        comparison.to_csv(output_path.with_name("hasil_threshold_comparison.csv"), index=False)
        oof.to_csv(output_path.with_name("hasil_threshold_oof_predictions.csv"), index=False)
        output_path.with_name("hasil_threshold_oof.json").write_text(
            json.dumps(
                {"class_order": list(CLASS_LABELS), "metrics": threshold_result["rows"]}, indent=2
            ),
            encoding="utf-8",
        )
        output_path.with_name("hasil_threshold_run.json").write_text(
            json.dumps(run_info, indent=2), encoding="utf-8"
        )
    return comparison, oof, run_info


def run_threshold_analysis_from_dataset(dataset_path=None, output=DEFAULT_IMPROVEMENT_OUTPUT):
    """Load the approved synthetic dataset/split and pass only its training partition on."""
    from data.generate import validate_dataset
    from data.preprocess import split_dataset
    from ai.ml.train import DEFAULT_DATASET

    dataset = validate_dataset(pd.read_csv(dataset_path or DEFAULT_DATASET))
    x_train, _x_holdout, y_train, _y_holdout = split_dataset(dataset)
    return run_threshold_analysis(x_train, y_train, output=output)
