"""Final holdout evaluation and later error-analysis utilities (ME-06/ME-07)."""

import hashlib
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)

from ai.ml.models import ARTIFACT_DIR
from ai.ml.train import DEFAULT_DATASET
from shared.features import CLASS_LABELS, FEATURE_NAMES

DEFAULT_EXPERIMENTS_DIR = Path("reports/model/experiments")
DEFAULT_FINAL_REPORT = DEFAULT_EXPERIMENTS_DIR / "hasil_evaluasi_final.json"
DEFAULT_FINAL_RUN = DEFAULT_EXPERIMENTS_DIR / "hasil_evaluasi_final_run.json"
DEFAULT_TRAINING_OOF = DEFAULT_EXPERIMENTS_DIR / "hasil_threshold_oof_predictions.csv"
DEFAULT_TRAIN_RUN = DEFAULT_EXPERIMENTS_DIR / "hasil_cv_run.json"
DEFAULT_ME07_REPORT = DEFAULT_EXPERIMENTS_DIR / "hasil_analisis_error_me07.json"
DEFAULT_ME07_PAIRS = DEFAULT_EXPERIMENTS_DIR / "hasil_analisis_error_pairs_me07.csv"
DEFAULT_ME07_PROFILES = DEFAULT_EXPERIMENTS_DIR / "hasil_analisis_error_profiles_me07.csv"


def evaluate_multiclass(y_true, y_pred, probabilities, class_labels):
    """Calculate final multiclass metrics with explicit class/probability ordering."""
    labels = list(class_labels)
    if labels != list(CLASS_LABELS):
        raise ValueError("Urutan kelas evaluasi harus rendah, sedang, tinggi.")
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    probability_array = np.asarray(probabilities, dtype=float)
    if y_true.ndim != 1 or y_pred.shape != y_true.shape or len(y_true) == 0:
        raise ValueError("Label aktual dan prediksi harus memiliki panjang sama dan tidak kosong.")
    if probability_array.shape != (len(y_true), len(labels)):
        raise ValueError("Bentuk probabilities tidak cocok dengan jumlah sampel dan kelas.")
    if not set(y_true).issubset(labels) or not set(y_pred).issubset(labels):
        raise ValueError("Label aktual/prediksi berada di luar kontrak kelas.")
    if not np.isfinite(probability_array).all() or (probability_array < 0).any() or (probability_array > 1).any():
        raise ValueError("Probabilitas harus finite dan berada pada [0, 1].")
    if not np.allclose(probability_array.sum(axis=1), 1.0, rtol=0, atol=1e-6):
        raise ValueError("Jumlah probabilitas tiap baris harus satu.")

    matrix = confusion_matrix(y_true, y_pred, labels=labels)
    report = classification_report(
        y_true,
        y_pred,
        labels=labels,
        target_names=labels,
        output_dict=True,
        zero_division=0,
    )
    try:
        roc_auc = float(
            roc_auc_score(
                y_true,
                probability_array,
                labels=labels,
                multi_class="ovr",
                average="macro",
            )
        )
        roc_auc_note = None
    except ValueError as error:
        roc_auc = None
        roc_auc_note = str(error)
    return {
        "n_samples": int(len(y_true)),
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "macro_f1": float(f1_score(y_true, y_pred, labels=labels, average="macro", zero_division=0)),
        "macro_precision": float(
            precision_score(y_true, y_pred, labels=labels, average="macro", zero_division=0)
        ),
        "macro_recall": float(recall_score(y_true, y_pred, labels=labels, average="macro", zero_division=0)),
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
            for label in labels
        },
        "classification_report": report,
        "class_order": labels,
        "confusion_matrix": matrix.tolist(),
        "tinggi_as_rendah": int(matrix[labels.index("tinggi"), labels.index("rendah")]),
        "tinggi_as_sedang": int(matrix[labels.index("tinggi"), labels.index("sedang")]),
        "false_positive_tinggi_rendah": int(matrix[labels.index("rendah"), labels.index("tinggi")]),
        "false_positive_tinggi_sedang": int(matrix[labels.index("sedang"), labels.index("tinggi")]),
        "prediction_distribution": {
            label: int(matrix[:, index].sum()) for index, label in enumerate(labels)
        },
        "roc_auc_ovr_macro": roc_auc,
        "roc_auc_note": roc_auc_note,
    }


def _read_rows_at_indices(dataset_path, indices, dataset_rows):
    indices = [int(index) for index in indices]
    if not indices or len(indices) != len(set(indices)):
        raise ValueError("Indeks partisi harus unik dan tidak kosong.")
    if min(indices) < 0 or max(indices) >= dataset_rows:
        raise ValueError("Indeks partisi berada di luar ukuran dataset tercatat.")
    selected_indices = set(indices)
    frame = pd.read_csv(
        dataset_path,
        usecols=[*FEATURE_NAMES, "risiko_stres"],
        skiprows=lambda line_number: line_number > 0 and line_number - 1 not in selected_indices,
    )
    if len(frame) != len(indices):
        raise ValueError("Jumlah baris CSV tidak cocok dengan identitas split yang tercatat.")
    frame.index = sorted(indices)
    return frame.loc[indices]


def _write_json_atomic(path, payload, exclusive=False):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if exclusive and path.exists():
        raise FileExistsError(f"Evaluasi ME-06 sudah dimulai; dilarang mengulang: {path}")
    fd, temporary_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    temporary_path = Path(temporary_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
            json.dump(payload, stream, indent=2, ensure_ascii=False, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        if exclusive:
            try:
                os.link(temporary_path, path)
            except FileExistsError:
                raise FileExistsError(
                    f"Evaluasi ME-06 sudah dimulai; dilarang mengulang: {path}"
                ) from None
        else:
            os.replace(temporary_path, path)
    finally:
        temporary_path.unlink(missing_ok=True)


def run_final_evaluation(
    dataset_path=DEFAULT_DATASET,
    artifact_dir=ARTIFACT_DIR,
    oof_predictions_path=DEFAULT_TRAINING_OOF,
    train_run_path=DEFAULT_TRAIN_RUN,
    report_path=DEFAULT_FINAL_REPORT,
    run_path=DEFAULT_FINAL_RUN,
):
    """Evaluate the pre-frozen ME-05 candidate once on the isolated holdout partition.

    The OOF source indices identify training rows. Only their complement is parsed from
    the CSV. A durable run marker is created before parsing any holdout row; its
    existence prevents a second holdout evaluation, including after an interrupted run.
    """
    from ai.ml.predict import load_model

    dataset_path = Path(dataset_path)
    artifact_dir = Path(artifact_dir)
    report_path = Path(report_path)
    run_path = Path(run_path)
    if not dataset_path.is_file():
        raise FileNotFoundError(f"Dataset ME-06 tidak ditemukan: {dataset_path}")
    if report_path.exists() or run_path.exists():
        raise FileExistsError("Artefak ME-06 sudah ada; evaluasi holdout tidak boleh diulang.")

    train_info = json.loads(Path(train_run_path).read_text(encoding="utf-8"))
    metadata_path = artifact_dir / "metadata.json"
    artifact_metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    model, loaded_metadata = load_model(artifact_dir)
    oof_indices = pd.read_csv(oof_predictions_path, usecols=["source_row_index"])[
        "source_row_index"
    ].astype(int).tolist()
    dataset_rows = train_info.get("dataset_rows")
    training_rows = train_info.get("training_rows")
    held_out_rows = train_info.get("held_out_rows_sealed")
    if not isinstance(dataset_rows, int) or not isinstance(training_rows, int):
        raise ValueError("Metadata split ME-01/02 tidak lengkap.")
    if training_rows + held_out_rows != dataset_rows or len(oof_indices) != training_rows:
        raise ValueError("Ukuran split dan indeks OOF tidak cocok dengan ME-01/02.")
    if len(set(oof_indices)) != len(oof_indices):
        raise ValueError("Indeks training OOF duplikat; hentikan sebelum membaca holdout.")
    expected_training_hash = train_info.get("training_data_sha256")
    if (
        artifact_metadata.get("training_data_sha256") != expected_training_hash
        or loaded_metadata != artifact_metadata
    ):
        raise ValueError("Fingerprint atau metadata artefak model tidak cocok dengan ME-01/02.")
    if train_info.get("selected_model") != "LogReg":
        raise ValueError("Kandidat ME-01/02 bukan Logistic Regression.")
    if (
        list(model.classes_) != list(CLASS_LABELS)
        or artifact_metadata.get("feature_names") != list(FEATURE_NAMES)
        or artifact_metadata.get("class_labels") != list(CLASS_LABELS)
        or artifact_metadata.get("high_risk_threshold") != 1.0
    ):
        raise ValueError("Kandidat final tidak cocok dengan konfigurasi yang disetujui.")
    params = model.named_steps["logisticregression"].get_params()
    if params["C"] != 1.0 or params["class_weight"] != "balanced" or params["max_iter"] != 1000:
        raise ValueError("Parameter Logistic Regression kandidat final tidak cocok.")
    if "standardscaler" not in model.named_steps:
        raise ValueError("Pipeline kandidat final tidak menyertakan StandardScaler.")
    if (
        train_info.get("split_random_state") != 42
        or train_info.get("stratified_test_size") != 0.2
        or train_info.get("dataset_type") != "synthetic"
    ):
        raise ValueError("Identitas split atau tipe dataset ME-01/02 tidak sesuai kontrak.")
    if report_path.exists() or run_path.exists():
        raise FileExistsError("Artefak ME-06 sudah ada; evaluasi holdout tidak boleh diulang.")
    training_set = set(oof_indices)
    holdout_indices = sorted(set(range(dataset_rows)) - training_set)
    if len(holdout_indices) != held_out_rows:
        raise ValueError("Komplemen indeks training tidak cocok dengan ukuran holdout tercatat.")
    holdout_hash = hashlib.sha256(
        json.dumps(holdout_indices, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    started_at = datetime.now(timezone.utc).isoformat()
    run_info = {
        "experiment_id": "ME-06-2026-12-06",
        "status": "started",
        "started_at_utc": started_at,
        "candidate_frozen_before_holdout": True,
        "candidate_source": "user-approved ME-05 Logistic Regression candidate",
        "model_name": artifact_metadata["model_name"],
        "model_version": artifact_metadata["model_version"],
        "model_sha256": artifact_metadata["model_sha256"],
        "training_data_sha256": expected_training_hash,
        "training_rows": training_rows,
        "dataset_rows": dataset_rows,
        "holdout_rows": held_out_rows,
        "holdout_indices_sha256": holdout_hash,
        "dataset_type": train_info["dataset_type"],
        "dataset_seed": artifact_metadata.get("dataset_seed"),
        "split": {
            "method": "stratified train_test_split; holdout indices are complement of saved ME-04 training OOF indices",
            "test_size": train_info["stratified_test_size"],
            "random_state": train_info["split_random_state"],
        },
        "class_order": list(CLASS_LABELS),
        "feature_names": list(FEATURE_NAMES),
        "model_config": artifact_metadata["model_config"],
        "prediction_strategy": "argmax",
        "high_risk_threshold": 1.0,
        "threshold_0_35_used": False,
        "tuning_or_selection_on_holdout": False,
        "holdout_accessed": False,
        "predictions_generated": False,
        "evaluation_complete": False,
        "failure_stage": None,
    }
    _write_json_atomic(run_path, run_info, exclusive=True)
    phase = "holdout_read"
    holdout_accessed = False
    predictions_generated = False
    try:
        partition = _read_rows_at_indices(dataset_path, holdout_indices, dataset_rows)
        holdout_accessed = True
        run_info.update({"holdout_accessed": True, "phase": "holdout_loaded"})
        _write_json_atomic(run_path, run_info)
        if tuple(partition.loc[:, list(FEATURE_NAMES)].columns) != FEATURE_NAMES:
            raise ValueError("Urutan fitur holdout tidak sesuai kontrak.")
        if partition.isna().any().any():
            raise ValueError("Baris holdout memuat nilai kosong atau NaN.")
        if set(partition["risiko_stres"].unique()) != set(CLASS_LABELS):
            raise ValueError("Holdout tidak memuat semua label kelas kontrak.")
        from shared.schemas import validate_features

        for row in partition.loc[:, list(FEATURE_NAMES)].to_dict(orient="records"):
            validate_features(row)
        x_holdout = partition.loc[:, list(FEATURE_NAMES)]
        y_holdout = partition["risiko_stres"].to_numpy()
        phase = "prediction"
        predictions = np.asarray(model.predict(x_holdout))
        probabilities = np.asarray(model.predict_proba(x_holdout), dtype=float)
        predictions_generated = True
        run_info.update({"predictions_generated": True, "phase": "prediction_complete"})
        _write_json_atomic(run_path, run_info)
        metrics = evaluate_multiclass(y_holdout, predictions, probabilities, list(model.classes_))
        run_info.update(
            {
                "status": "complete",
                "evaluation_complete": True,
                "completed_at_utc": datetime.now(timezone.utc).isoformat(),
                "phase": "complete",
            }
        )
        report = {
            "experiment_id": run_info["experiment_id"],
            "metrics": metrics,
            "run": run_info,
            "interpretation_limit": (
                "One final evaluation of the fixed candidate on the synthetic holdout; "
                "not clinical validation or evidence of real-world generalization."
            ),
        }
        _write_json_atomic(report_path, report, exclusive=True)
        _write_json_atomic(run_path, run_info)
        return report
    except Exception as error:
        run_info.update(
            {
                "status": "failed_no_retry",
                "failure_stage": phase,
                "holdout_accessed": holdout_accessed,
                "predictions_generated": predictions_generated,
                "evaluation_complete": False,
                "error_type": type(error).__name__,
                "completed_at_utc": datetime.now(timezone.utc).isoformat(),
            }
        )
        try:
            _write_json_atomic(run_path, run_info)
        except Exception:
            pass
        raise RuntimeError(
            f"ME-06 dihentikan pada tahap {phase}; jangan mengulang evaluasi holdout."
        ) from error


def analyze_errors(
    features,
    y_true,
    y_pred,
    probabilities=None,
    class_labels=CLASS_LABELS,
    minimum_profile_size=5,
):
    """Summarize error directions and anonymous feature profiles; never emit row data."""
    labels = list(class_labels)
    if labels != list(CLASS_LABELS):
        raise ValueError("Urutan kelas harus rendah, sedang, tinggi.")
    if not isinstance(features, pd.DataFrame) or tuple(features.columns) != FEATURE_NAMES:
        raise ValueError("features harus DataFrame dengan urutan FEATURE_NAMES dan tanpa kolom tambahan.")
    if features.empty or features.isna().any().any():
        raise ValueError("features tidak boleh kosong atau memuat nilai hilang.")
    try:
        feature_values = features.to_numpy(dtype=float)
    except (TypeError, ValueError) as error:
        raise ValueError("Semua fitur harus numerik.") from error
    if not np.isfinite(feature_values).all():
        raise ValueError("Semua fitur harus finite.")

    actual = np.asarray(y_true, dtype=object)
    predicted = np.asarray(y_pred, dtype=object)
    if actual.ndim != 1 or predicted.shape != actual.shape or len(actual) != len(features):
        raise ValueError("features, y_true, dan y_pred harus memiliki jumlah baris yang sama.")
    if not set(actual).issubset(labels) or not set(predicted).issubset(labels):
        raise ValueError("Label aktual/prediksi berada di luar kelas kontrak.")
    if (
        isinstance(minimum_profile_size, bool)
        or not isinstance(minimum_profile_size, int)
        or minimum_profile_size < 1
    ):
        raise ValueError("minimum_profile_size harus integer positif.")

    probability_array = None
    if probabilities is not None:
        probability_array = np.asarray(probabilities, dtype=float)
        if probability_array.shape != (len(actual), len(labels)):
            raise ValueError("probabilities harus satu baris per sampel dan satu kolom per kelas.")
        if (
            not np.isfinite(probability_array).all()
            or (probability_array < 0).any()
            or (probability_array > 1).any()
            or not np.allclose(probability_array.sum(axis=1), 1.0, rtol=0, atol=1e-6)
        ):
            raise ValueError("probabilities harus finite, pada [0, 1], dan tiap baris berjumlah satu.")

    matrix = confusion_matrix(actual, predicted, labels=labels)
    directed_errors = []
    for actual_index, actual_label in enumerate(labels):
        for predicted_index, predicted_label in enumerate(labels):
            if actual_index != predicted_index and matrix[actual_index, predicted_index]:
                directed_errors.append(
                    {
                        "actual": actual_label,
                        "predicted": predicted_label,
                        "count": int(matrix[actual_index, predicted_index]),
                    }
                )
    directed_errors.sort(key=lambda item: (-item["count"], item["actual"], item["predicted"]))
    bidirectional_pairs = []
    for left_index, left_label in enumerate(labels):
        for right_index in range(left_index + 1, len(labels)):
            count = int(matrix[left_index, right_index] + matrix[right_index, left_index])
            if count:
                bidirectional_pairs.append(
                    {"classes": [left_label, labels[right_index]], "count": count}
                )
    bidirectional_pairs.sort(key=lambda item: (-item["count"], item["classes"]))

    masks = {
        "all_correct": actual == predicted,
        "all_errors": actual != predicted,
        "high_correct": (actual == "tinggi") & (predicted == "tinggi"),
        "high_to_medium": (actual == "tinggi") & (predicted == "sedang"),
        "high_to_low": (actual == "tinggi") & (predicted == "rendah"),
    }
    profiles = []
    uncertainty_profiles = []
    for group, mask in masks.items():
        count = int(mask.sum())
        profile_status = "available" if count >= minimum_profile_size else "suppressed_small_group"
        for feature_name in FEATURE_NAMES:
            row = {
                "group": group,
                "n": count,
                "feature": feature_name,
                "status": profile_status,
                "mean": None,
                "median": None,
                "std": None,
                "q25": None,
                "q75": None,
            }
            if profile_status == "available":
                values = features.loc[:, feature_name].to_numpy(dtype=float)[mask]
                row.update(
                    {
                        "mean": float(np.mean(values)),
                        "median": float(np.median(values)),
                        "std": float(np.std(values, ddof=1)) if count > 1 else None,
                        "q25": float(np.quantile(values, 0.25)),
                        "q75": float(np.quantile(values, 0.75)),
                    }
                )
            profiles.append(row)

        uncertainty = {"group": group, "n": count, "status": profile_status}
        if probability_array is not None and profile_status == "available":
            group_probs = probability_array[mask]
            sorted_probs = np.sort(group_probs, axis=1)
            true_columns = np.asarray([labels.index(label) for label in actual[mask]])
            true_probs = group_probs[np.arange(count), true_columns]
            entropy = -np.sum(
                np.where(group_probs > 0, group_probs * np.log(np.clip(group_probs, 1e-15, 1)), 0),
                axis=1,
            )
            uncertainty.update(
                {
                    "mean_top_probability": float(group_probs.max(axis=1).mean()),
                    "mean_true_class_probability": float(true_probs.mean()),
                    "mean_top_two_margin": float((sorted_probs[:, -1] - sorted_probs[:, -2]).mean()),
                    "mean_entropy": float(entropy.mean()),
                }
            )
        else:
            uncertainty.update(
                {
                    "mean_top_probability": None,
                    "mean_true_class_probability": None,
                    "mean_top_two_margin": None,
                    "mean_entropy": None,
                }
            )
        uncertainty_profiles.append(uncertainty)

    return {
        "n_samples": int(len(actual)),
        "n_correct": int(np.trace(matrix)),
        "n_errors": int(len(actual) - np.trace(matrix)),
        "accuracy": float(np.trace(matrix) / len(actual)),
        "class_order": labels,
        "confusion_matrix": matrix.tolist(),
        "directed_errors": directed_errors,
        "bidirectional_error_pairs": bidirectional_pairs,
        "high_to_medium": int(matrix[labels.index("tinggi"), labels.index("sedang")]),
        "high_to_low": int(matrix[labels.index("tinggi"), labels.index("rendah")]),
        "medium_to_high": int(matrix[labels.index("sedang"), labels.index("tinggi")]),
        "medium_to_low": int(matrix[labels.index("sedang"), labels.index("rendah")]),
        "low_to_medium": int(matrix[labels.index("rendah"), labels.index("sedang")]),
        "low_to_high": int(matrix[labels.index("rendah"), labels.index("tinggi")]),
        "minimum_profile_size": minimum_profile_size,
        "feature_profiles": profiles,
        "uncertainty_profiles": uncertainty_profiles,
        "interpretation": "Descriptive associations only; no causal or clinical inference.",
    }


def analyze_saved_oof_errors(
    dataset_path=DEFAULT_DATASET,
    oof_predictions_path=DEFAULT_TRAINING_OOF,
    train_run_path=DEFAULT_TRAIN_RUN,
    threshold_oof_path=DEFAULT_EXPERIMENTS_DIR / "hasil_threshold_oof.json",
    threshold_run_path=DEFAULT_EXPERIMENTS_DIR / "hasil_threshold_run.json",
    final_report_path=DEFAULT_FINAL_REPORT,
    final_run_path=DEFAULT_FINAL_RUN,
    output_dir=DEFAULT_EXPERIMENTS_DIR,
):
    """Analyze saved ME-04 nested-CV training OOF and attach ME-06 aggregates only.

    This function only reads training feature rows identified by the saved OOF index
    artifact. It does not load final model predictions, train estimators, or open
    holdout rows. ME-06 contributes its already-saved aggregate metrics/confusion matrix.
    """
    from ai.ml.models import _read_training_rows_at_indices
    from ai.ml.train import training_data_fingerprint

    output_dir = Path(output_dir)
    report_path = output_dir / DEFAULT_ME07_REPORT.name
    pairs_path = output_dir / DEFAULT_ME07_PAIRS.name
    profiles_path = output_dir / DEFAULT_ME07_PROFILES.name
    if any(path.exists() for path in (report_path, pairs_path, profiles_path)):
        raise FileExistsError("Artefak ME-07 sudah ada; tidak akan ditimpa.")

    train_info = json.loads(Path(train_run_path).read_text(encoding="utf-8"))
    threshold_run = json.loads(Path(threshold_run_path).read_text(encoding="utf-8"))
    threshold_oof = json.loads(Path(threshold_oof_path).read_text(encoding="utf-8"))
    final_report = json.loads(Path(final_report_path).read_text(encoding="utf-8"))
    final_run = json.loads(Path(final_run_path).read_text(encoding="utf-8"))
    oof = pd.read_csv(oof_predictions_path)
    required_oof_columns = {
        "source_row_index", "outer_fold", "y_true", "p_rendah", "p_sedang", "p_tinggi", "selected_C"
    }
    if not required_oof_columns.issubset(oof.columns):
        raise ValueError("Kolom wajib OOF ME-04 tidak lengkap.")
    if final_run.get("status") != "complete" or not final_run.get("evaluation_complete"):
        raise ValueError("Hasil ME-06 tersimpan tidak berstatus complete.")
    expected_fingerprint = train_info.get("training_data_sha256")
    if (
        threshold_run.get("training_data_sha256") != expected_fingerprint
        or final_run.get("training_data_sha256") != expected_fingerprint
    ):
        raise ValueError("Fingerprint training ME-01/02, ME-04, dan ME-06 tidak cocok.")
    if train_info.get("dataset_type") != "synthetic" or train_info.get("selected_model") != "LogReg":
        raise ValueError("Sumber eksperimen training tidak cocok dengan kandidat terdokumentasi.")
    if len(oof) != train_info.get("training_rows") or oof["source_row_index"].duplicated().any():
        raise ValueError("Cakupan atau indeks baris OOF tidak valid.")
    if threshold_oof.get("class_order") != list(CLASS_LABELS):
        raise ValueError("Urutan kelas laporan OOF tidak valid.")
    if threshold_run.get("cv_folds") != 5 or train_info.get("cv_folds") != 5:
        raise ValueError("ME-07 membutuhkan artefak OOF dari Stratified 5-Fold CV.")
    if set(oof["outer_fold"].astype(int)) != set(range(1, 6)):
        raise ValueError("OOF harus mencakup lima outer fold.")

    training_indices = oof["source_row_index"].astype(int).tolist()
    x_train, y_train = _read_training_rows_at_indices(dataset_path, training_indices)
    if tuple(x_train.columns) != FEATURE_NAMES:
        raise ValueError("Fitur training tidak mengikuti kontrak.")
    if training_data_fingerprint(x_train, y_train) != expected_fingerprint:
        raise ValueError("Fingerprint fitur/label training tidak cocok dengan eksperimen ME-01/02.")
    if y_train.astype(str).tolist() != oof["y_true"].astype(str).tolist():
        raise ValueError("Label OOF berbeda dari label training pada indeks sumber yang sama.")
    probabilities = oof.loc[:, ["p_rendah", "p_sedang", "p_tinggi"]].to_numpy(dtype=float)
    if not np.isfinite(probabilities).all() or (probabilities < 0).any() or (probabilities > 1).any():
        raise ValueError("Probabilitas OOF tidak valid.")
    if not np.allclose(probabilities.sum(axis=1), 1.0, rtol=0, atol=1e-6):
        raise ValueError("Probabilitas OOF tidak berjumlah satu.")
    oof_predictions = np.asarray(CLASS_LABELS)[probabilities.argmax(axis=1)]
    oof_analysis = analyze_errors(
        x_train,
        oof["y_true"].astype(str).to_numpy(),
        oof_predictions,
        probabilities=probabilities,
        class_labels=CLASS_LABELS,
        minimum_profile_size=5,
    )
    threshold_baseline = next(
        (row for row in threshold_oof.get("metrics", []) if row.get("threshold") == 1.0), None
    )
    if threshold_baseline is None or threshold_baseline.get("confusion_matrix") != oof_analysis["confusion_matrix"]:
        raise ValueError("Matriks argmax hasil turunan OOF tidak cocok dengan artefak ME-04 tersimpan.")

    holdout_metrics = final_report.get("metrics", {})
    holdout_matrix = holdout_metrics.get("confusion_matrix")
    if final_report.get("experiment_id") != "ME-06-2026-12-06" or not isinstance(holdout_matrix, list):
        raise ValueError("Artefak agregat ME-06 tidak lengkap atau bukan run final yang diharapkan.")
    if len(holdout_matrix) != 3 or any(len(row) != 3 for row in holdout_matrix):
        raise ValueError("Confusion matrix ME-06 harus berukuran 3x3.")
    holdout_matrix_array = np.asarray(holdout_matrix)
    model_steps = final_run.get("model_config", {}).get("steps", [])
    if (
        not np.issubdtype(holdout_matrix_array.dtype, np.integer)
        or (holdout_matrix_array < 0).any()
        or int(holdout_matrix_array.sum()) != holdout_metrics.get("n_samples")
        or final_run.get("class_order") != list(CLASS_LABELS)
        or holdout_metrics.get("class_order") != list(CLASS_LABELS)
        or final_run.get("prediction_strategy") != "argmax"
        or final_run.get("high_risk_threshold") != 1.0
        or not final_run.get("candidate_frozen_before_holdout")
        or final_run.get("tuning_or_selection_on_holdout") is not False
        or len(model_steps) != 2
        or model_steps[0].get("class") != "StandardScaler"
        or model_steps[1].get("class") != "LogisticRegression"
        or model_steps[1].get("parameters", {}).get("C") != 1.0
        or model_steps[1].get("parameters", {}).get("class_weight") != "balanced"
        or model_steps[1].get("parameters", {}).get("max_iter") != 1000
    ):
        raise ValueError("Matriks atau konfigurasi ME-06 tidak konsisten dengan run final tersimpan.")
    support = holdout_matrix_array.sum(axis=1)
    predicted_counts = holdout_matrix_array.sum(axis=0)
    diagonal = np.diag(holdout_matrix_array)
    recalls = np.divide(diagonal, support, out=np.zeros(3, dtype=float), where=support != 0)
    precisions = np.divide(diagonal, predicted_counts, out=np.zeros(3, dtype=float), where=predicted_counts != 0)
    f1s = np.divide(2 * precisions * recalls, precisions + recalls,
                    out=np.zeros(3, dtype=float), where=(precisions + recalls) != 0)
    if (
        not np.isclose(float(f1s.mean()), holdout_metrics.get("macro_f1"), atol=1e-12, rtol=0)
        or not np.isclose(float(recalls[2]), holdout_metrics.get("recall_tinggi"), atol=1e-12, rtol=0)
        or not np.isclose(float(precisions[2]), holdout_metrics.get("precision_tinggi"), atol=1e-12, rtol=0)
        or int(holdout_matrix_array[2, 1]) != holdout_metrics.get("tinggi_as_sedang")
        or int(holdout_matrix_array[2, 0]) != holdout_metrics.get("tinggi_as_rendah")
        or int(holdout_matrix_array[0, 2]) != holdout_metrics.get("false_positive_tinggi_rendah")
        or int(holdout_matrix_array[1, 2]) != holdout_metrics.get("false_positive_tinggi_sedang")
        or holdout_metrics.get("prediction_distribution")
        != {label: int(predicted_counts[index]) for index, label in enumerate(CLASS_LABELS)}
        or any(
            holdout_metrics.get("per_class", {}).get(label, {}).get("support") != int(support[index])
            for index, label in enumerate(CLASS_LABELS)
        )
    ):
        raise ValueError("Metrik/kesalahan ME-06 tidak dapat direkonsiliasi dengan confusion matrix.")
    holdout_pairs = []
    oof_pair_lookup = {
        (row["actual"], row["predicted"]): row["count"] for row in oof_analysis["directed_errors"]
    }
    for actual_index, actual_label in enumerate(CLASS_LABELS):
        for predicted_index, predicted_label in enumerate(CLASS_LABELS):
            if actual_index != predicted_index:
                holdout_pairs.append(
                    {
                        "actual": actual_label,
                        "predicted": predicted_label,
                        "training_oof_count": int(oof_pair_lookup.get((actual_label, predicted_label), 0)),
                        "holdout_aggregate_count": int(holdout_matrix[actual_index][predicted_index]),
                    }
                )

    holdout_bidirectional = []
    for left_index, left_label in enumerate(CLASS_LABELS):
        for right_index in range(left_index + 1, len(CLASS_LABELS)):
            holdout_bidirectional.append(
                {
                    "classes": [left_label, CLASS_LABELS[right_index]],
                    "count": int(holdout_matrix[left_index][right_index] + holdout_matrix[right_index][left_index]),
                }
            )
    holdout_bidirectional.sort(key=lambda item: (-item["count"], item["classes"]))

    report = {
        "experiment_id": "ME-07-2026-12-06",
        "analysis_scope": "saved nested-CV training OOF plus saved ME-06 aggregate-only results",
        "training_oof": {
            "source": str(oof_predictions_path),
            "training_data_sha256": expected_fingerprint,
            "n_samples": int(len(oof)),
            "class_order": list(CLASS_LABELS),
            "features": list(FEATURE_NAMES),
            "model_procedure": threshold_run.get("selected_model_strategy"),
            "outer_folds": int(threshold_run.get("cv_folds", 5)),
            "cv_random_state": threshold_run.get("cv_random_state"),
            "selected_C_by_fold": {
                str(int(fold)): float(group["selected_C"].iloc[0])
                for fold, group in oof.groupby("outer_fold", sort=True)
            },
            "prediction_rule": "argmax of saved OOF probabilities in rendah/sedang/tinggi order (threshold 1.0 equivalent)",
            "analysis": oof_analysis,
            "model_scope_caveat": (
                "ME-04 nested OOF selected C per outer fold; this is not OOF from a single fixed-C=1.0 model "
                "and is not the final ME-06 holdout model."
            ),
        },
        "me06_holdout_aggregate_only": {
            "source": str(final_report_path),
            "n_samples": holdout_metrics.get("n_samples"),
            "class_order": holdout_metrics.get("class_order"),
            "confusion_matrix": holdout_matrix,
            "macro_f1": holdout_metrics.get("macro_f1"),
            "recall_tinggi": holdout_metrics.get("recall_tinggi"),
            "precision_tinggi": holdout_metrics.get("precision_tinggi"),
            "tinggi_as_sedang": holdout_metrics.get("tinggi_as_sedang"),
            "tinggi_as_rendah": holdout_metrics.get("tinggi_as_rendah"),
            "false_positive_tinggi_rendah": holdout_metrics.get("false_positive_tinggi_rendah"),
            "false_positive_tinggi_sedang": holdout_metrics.get("false_positive_tinggi_sedang"),
            "directed_error_pairs": holdout_pairs,
            "bidirectional_error_pairs": holdout_bidirectional,
            "sample_level_features_or_predictions": "unavailable in saved ME-06 artifact; holdout was not reopened",
        },
        "interpretation": {
            "causality": "Feature profiles are descriptive and do not establish causes.",
            "clinical_scope": "Synthetic-data analysis; does not establish clinical validity or real-world generalization.",
            "use": "May inform human-reviewed prioritization discussions only; not diagnosis or academic decisions.",
            "overlap_and_uncertainty": (
                "OOF high-to-medium rows have lower mean top probability and top-two margin than correctly predicted high rows; "
                "this is consistent with less separated model scores on this synthetic sample, not proof of class overlap in real students."
            ),
        },
    }
    pair_frame = pd.DataFrame(holdout_pairs)
    pair_frame.to_csv(pairs_path, index=False)
    profile_frame = pd.DataFrame(oof_analysis["feature_profiles"])
    profile_frame.insert(0, "data_scope", "ME-04 nested training OOF; not final fixed-C holdout")
    profile_frame.to_csv(profiles_path, index=False)
    _write_json_atomic(report_path, report, exclusive=True)
    return report


def audit_high_risk_recall(y_true, y_pred, offline_gender):
    """Audit high-risk ('tinggi') recall per offline gender group ('L' and 'P')."""
    y_true_arr = np.asarray(y_true)
    y_pred_arr = np.asarray(y_pred)
    gender_arr = np.asarray(offline_gender)

    if not (len(y_true_arr) == len(y_pred_arr) == len(gender_arr)) or len(y_true_arr) == 0:
        raise ValueError("y_true, y_pred, dan offline_gender harus memiliki panjang sama dan tidak kosong.")

    allowed_labels = set(CLASS_LABELS)
    if not set(y_true_arr).issubset(allowed_labels) or not set(y_pred_arr).issubset(allowed_labels):
        raise ValueError("Label y_true dan y_pred harus berada pada kelas kontrak.")

    target_groups = ("L", "P")
    if not set(gender_arr).issubset(set(target_groups)):
        raise ValueError("offline_gender hanya boleh berisi nilai 'L' atau 'P'.")

    groups_summary = {}
    defined_recalls = {}

    for group in target_groups:
        mask = gender_arr == group
        n_group = int(np.sum(mask))
        actual_high_mask = mask & (y_true_arr == "tinggi")
        n_high = int(np.sum(actual_high_mask))

        if n_high == 0:
            recall_value = None
            status = "undefined_no_positive"
        else:
            tp_high = int(np.sum(actual_high_mask & (y_pred_arr == "tinggi")))
            recall_value = float(tp_high / n_high)
            status = "defined"
            defined_recalls[group] = recall_value

        groups_summary[group] = {
            "n_group": n_group,
            "n_high": n_high,
            "recall_tinggi": recall_value,
            "status": status,
        }

    if len(defined_recalls) == 2:
        recall_l = defined_recalls["L"]
        recall_p = defined_recalls["P"]
        disparity_abs = float(abs(recall_l - recall_p))
        max_recall = max(recall_l, recall_p)
        min_recall = min(recall_l, recall_p)
        disparity_ratio = float(min_recall / max_recall) if max_recall > 0 else None
    else:
        disparity_abs = None
        disparity_ratio = None

    return {
        "target_class": "tinggi",
        "groups": groups_summary,
        "disparity_abs": disparity_abs,
        "disparity_ratio": disparity_ratio,
        "notes": (
            "Audit fairness offline; gender bukan fitur/input aplikasi. "
            "Grup tanpa kasus positif 'tinggi' dilaporkan tidak terdefinisi."
        ),
    }
