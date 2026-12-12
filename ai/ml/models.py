import hashlib
import json
import math
import os
import shutil
import tempfile
import threading
import uuid
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import StandardScaler

from shared.features import CLASS_LABELS, FEATURE_NAMES

ARTIFACT_DIR = Path(__file__).resolve().parent / "artifacts"
_EXPORT_LOCK = threading.Lock()
PARITY_FEATURES = pd.DataFrame(
    [
        [4, 18, 7.0, 0, 5.0, 3, 3, 3.2],
        [2, 24, 5.0, 8, 10.0, 1, 2, 2.7],
        [7, 12, 8.0, 2, 4.0, 4, 4, 3.6],
    ],
    columns=FEATURE_NAMES,
)

"""Model factories only. No training, model selection or test-set evaluation on import."""


def candidate_models():
    return {
        "Baseline": DummyClassifier(strategy="most_frequent"),
        "LogReg": make_pipeline(
            StandardScaler(), LogisticRegression(class_weight="balanced", max_iter=1000)
        ),
        "RandomForest": RandomForestClassifier(
            n_estimators=200, min_samples_leaf=3, class_weight="balanced", random_state=42
        ),
        "MLP": make_pipeline(
            StandardScaler(),
            MLPClassifier(hidden_layer_sizes=(16,), max_iter=2000, random_state=42),
        ),
    }


def _json_safe(value):
    if isinstance(value, dict):
        return {str(key): _json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    if isinstance(value, np.generic):
        return value.item()
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    return repr(value)


def _model_configuration(model):
    if isinstance(model, Pipeline):
        return {
            "estimator_class": type(model).__name__,
            "steps": [
                {
                    "name": name,
                    "class": type(step).__name__,
                    "parameters": _json_safe(step.get_params(deep=False)),
                }
                for name, step in model.steps
            ],
        }
    return {
        "estimator_class": type(model).__name__,
        "parameters": _json_safe(model.get_params(deep=False)),
    }


def _validate_export_metadata(model, metadata):
    required = (
        "model_name",
        "model_version",
        "training_dataset_type",
        "experiment_reference",
        "feature_names",
        "class_labels",
        "high_risk_threshold",
        "sklearn_version",
        "training_data_sha256",
        "training_rows",
        "training_seed",
        "split_random_state",
        "model_config",
        "preprocessing",
    )
    if not isinstance(metadata, dict) or any(key not in metadata for key in required):
        raise ValueError("Metadata ekspor tidak lengkap menurut kontrak ME-05.")
    for key in ("model_name", "model_version", "training_dataset_type", "experiment_reference"):
        if not isinstance(metadata[key], str) or not metadata[key].strip():
            raise ValueError(f"Metadata {key} wajib berupa teks tidak kosong.")
    if metadata["feature_names"] != list(FEATURE_NAMES):
        raise ValueError("Urutan fitur metadata berbeda dari FEATURE_NAMES.")
    classes = list(getattr(model, "classes_", []))
    if len(classes) != 3 or set(classes) != set(CLASS_LABELS):
        raise ValueError("Model harus memiliki tepat tiga kelas kontrak.")
    if metadata["class_labels"] != classes:
        raise ValueError("Urutan kelas metadata harus sama dengan model.classes_.")
    threshold = metadata["high_risk_threshold"]
    if isinstance(threshold, bool) or not isinstance(threshold, (int, float)):
        raise ValueError("high_risk_threshold harus berupa angka.")
    if not math.isfinite(threshold) or not 0 <= threshold <= 1:
        raise ValueError("high_risk_threshold harus finite dan berada pada [0, 1].")
    if metadata["sklearn_version"] != sklearn.__version__:
        raise ValueError("Versi scikit-learn metadata tidak cocok dengan runtime.")
    fingerprint = metadata["training_data_sha256"]
    if not isinstance(fingerprint, str) or len(fingerprint) != 64:
        raise ValueError("Fingerprint data training harus berupa SHA-256.")
    try:
        int(fingerprint, 16)
    except ValueError as error:
        raise ValueError("Fingerprint data training bukan SHA-256 heksadesimal.") from error
    if not isinstance(metadata["training_rows"], int) or metadata["training_rows"] < 1:
        raise ValueError("training_rows harus bilangan bulat positif.")
    if hasattr(model, "feature_names_in_") and list(model.feature_names_in_) != list(FEATURE_NAMES):
        raise ValueError("Fitur model tidak cocok dengan kontrak atau urutannya.")
    if not callable(getattr(model, "predict", None)) or not callable(
        getattr(model, "predict_proba", None)
    ):
        raise ValueError("Model ekspor harus menyediakan predict dan predict_proba.")


def _write_json(path, data):
    temporary_path = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
    try:
        with temporary_path.open("w", encoding="utf-8", newline="\n") as stream:
            json.dump(data, stream, indent=2, ensure_ascii=False, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary_path, path)
    finally:
        temporary_path.unlink(missing_ok=True)


def export_model(model, metadata, output_dir=ARTIFACT_DIR, parity_features=None):
    """Export and verify a model/metadata directory bundle before publishing it.

    The bundle is staged and validated before the previous directory is renamed to a
    backup. On ordinary publication errors that backup is restored. The two fixed
    files cannot be replaced atomically as a pair on Windows; a forced process/host
    termination between the two directory renames can leave the canonical path absent,
    but cannot publish a mixed or partially written model/metadata pair.
    """
    target = Path(output_dir).resolve()
    parent = target.parent
    parent.mkdir(parents=True, exist_ok=True)
    metadata = dict(metadata)
    _validate_export_metadata(model, metadata)
    fixtures = PARITY_FEATURES.copy() if parity_features is None else parity_features.copy()
    if not isinstance(fixtures, pd.DataFrame) or tuple(fixtures.columns) != FEATURE_NAMES:
        raise ValueError("Fixture parity harus DataFrame dengan urutan FEATURE_NAMES.")
    if fixtures.empty or not np.isfinite(fixtures.to_numpy(dtype=float)).all():
        raise ValueError("Fixture parity harus berisi fitur finite.")

    stage = Path(tempfile.mkdtemp(prefix=".model-export-stage-", dir=parent))
    backup = parent / f".model-export-backup-{uuid.uuid4().hex}"
    try:
        if target.exists():
            if not target.is_dir():
                raise ValueError("output_dir harus berupa direktori artefak.")
            allowed = {".gitkeep", "model.joblib", "metadata.json"}
            unexpected = {entry.name for entry in target.iterdir()} - allowed
            if unexpected:
                raise ValueError(
                    f"Direktori artefak memuat file lain yang tidak dikelola: {sorted(unexpected)}"
                )
            keep_file = target / ".gitkeep"
            if keep_file.exists():
                shutil.copy2(keep_file, stage / ".gitkeep")
        staged_model_path = stage / "model.joblib"
        joblib.dump(model, staged_model_path, compress=3)
        model_digest = hashlib.sha256(staged_model_path.read_bytes()).hexdigest()
        before_classes = list(model.classes_)
        before_predictions = np.asarray(model.predict(fixtures))
        before_probabilities = np.asarray(model.predict_proba(fixtures), dtype=float)
        if before_probabilities.shape != (len(fixtures), len(before_classes)):
            raise ValueError("Bentuk probabilitas model sebelum ekspor tidak konsisten.")
        if not np.isfinite(before_probabilities).all():
            raise ValueError("Model menghasilkan probabilitas non-finite pada fixture parity.")
        staged_model = joblib.load(staged_model_path)
        after_classes = list(staged_model.classes_)
        after_predictions = np.asarray(staged_model.predict(fixtures))
        after_probabilities = np.asarray(staged_model.predict_proba(fixtures), dtype=float)
        if before_classes != after_classes or not np.array_equal(
            before_predictions, after_predictions
        ):
            raise RuntimeError("Label atau urutan kelas berubah setelah reload model.")
        if before_probabilities.shape != after_probabilities.shape:
            raise RuntimeError("Bentuk probabilitas berubah setelah reload model.")
        max_probability_delta = float(np.max(np.abs(before_probabilities - after_probabilities)))
        if not np.allclose(before_probabilities, after_probabilities, rtol=1e-12, atol=1e-12):
            raise RuntimeError("Probabilitas berubah melebihi toleransi parity 1e-12.")

        metadata.update(
            {
                "model_sha256": model_digest,
                "model_config": metadata.get("model_config") or _model_configuration(model),
                "export_verification": {
                    "status": "passed",
                    "fixture_type": "fixed synthetic feature rows; no respondents or holdout",
                    "fixture_rows": int(len(fixtures)),
                    "predictions_equal": True,
                    "probabilities_equal": True,
                    "probability_rtol": 1e-12,
                    "probability_atol": 1e-12,
                    "max_probability_abs_difference": max_probability_delta,
                    "class_order_equal": True,
                },
            }
        )
        _validate_export_metadata(model, metadata)
        _write_json(stage / "metadata.json", metadata)
        from ai.ml.predict import load_model

        loaded_model, loaded_metadata = load_model(stage)
        if loaded_metadata != metadata or list(loaded_model.classes_) != before_classes:
            raise RuntimeError(
                "Metadata atau urutan kelas gagal divalidasi melalui loader aplikasi."
            )
        if not np.array_equal(
            loaded_model.predict(fixtures), before_predictions
        ) or not np.allclose(
            loaded_model.predict_proba(fixtures), before_probabilities, rtol=1e-12, atol=1e-12
        ):
            raise RuntimeError("Parity melalui loader aplikasi gagal.")

        with _EXPORT_LOCK:
            had_previous = target.exists()
            try:
                if had_previous:
                    os.replace(target, backup)
                os.replace(stage, target)
            except Exception:
                if target.exists() and backup.exists():
                    shutil.rmtree(target)
                if backup.exists():
                    os.replace(backup, target)
                raise
            if backup.exists():
                shutil.rmtree(backup, ignore_errors=True)
        return {"artifact_dir": str(target), "metadata": metadata}
    finally:
        if stage.exists():
            shutil.rmtree(stage, ignore_errors=True)
        if backup.exists() and target.exists():
            shutil.rmtree(backup, ignore_errors=True)


def _read_training_rows_at_indices(dataset_path, training_indices):
    """Parse only the previously validated training row indices from the source CSV."""
    training_indices = [int(index) for index in training_indices]
    if len(training_indices) != len(set(training_indices)) or not training_indices:
        raise ValueError("Indeks training harus unik dan tidak kosong.")
    training_index_set = set(training_indices)
    frame = pd.read_csv(
        dataset_path,
        usecols=[*FEATURE_NAMES, "risiko_stres"],
        skiprows=lambda line_number: line_number > 0 and line_number - 1 not in training_index_set,
    )
    ordered_source_indices = sorted(training_indices)
    if len(frame) != len(training_indices):
        raise ValueError("Baris training yang dibaca tidak cocok dengan indeks OOF.")
    frame.index = ordered_source_indices
    frame = frame.loc[training_indices]
    x_train = frame.loc[:, list(FEATURE_NAMES)]
    y_train = frame["risiko_stres"]
    return x_train, y_train


def export_baseline_candidate_from_oof(
    dataset_path=None,
    output_dir=ARTIFACT_DIR,
    oof_predictions_path="reports/model/experiments/hasil_threshold_oof_predictions.csv",
    baseline_run_path="reports/model/experiments/hasil_cv_run.json",
    threshold_run_path="reports/model/experiments/hasil_threshold_run.json",
):
    """Fit/export only the already-selected ME-02 baseline using saved training indices.

    OOF indices are used to skip every non-training CSV row before parsing columns.
    Fingerprints from ME-02 and ME-04 must match before fitting.
    """
    from ai.ml.train import DEFAULT_DATASET, _validate_training_inputs, training_data_fingerprint

    dataset_path = Path(dataset_path or DEFAULT_DATASET)
    oof = pd.read_csv(oof_predictions_path, usecols=["source_row_index"])
    training_indices = oof["source_row_index"].astype(int).tolist()
    baseline_run = json.loads(Path(baseline_run_path).read_text(encoding="utf-8"))
    threshold_run = json.loads(Path(threshold_run_path).read_text(encoding="utf-8"))
    expected_fingerprints = {
        baseline_run.get("training_data_sha256"),
        threshold_run.get("training_data_sha256"),
    }
    if len(expected_fingerprints) != 1 or None in expected_fingerprints:
        raise ValueError("Fingerprint training ME-02 dan ME-04 tidak cocok.")
    if baseline_run.get("selected_model") != "LogReg":
        raise ValueError("ME-01/02 tidak menetapkan Logistic Regression sebagai kandidat ekspor.")
    if len(training_indices) != baseline_run.get("training_rows"):
        raise ValueError("Jumlah indeks OOF tidak cocok dengan ukuran training ME-02.")
    x_train, y_train = _read_training_rows_at_indices(dataset_path, training_indices)
    _validate_training_inputs(x_train, y_train)
    fingerprint = training_data_fingerprint(x_train, y_train)
    if fingerprint not in expected_fingerprints:
        raise ValueError("Fingerprint training hasil pemuatan tidak cocok dengan ME-02/04.")

    model = candidate_models()["LogReg"]
    model.fit(x_train, y_train)
    metadata = {
        "model_name": "Logistic Regression",
        "model_version": "me05-provisional-cv-candidate",
        "training_dataset_type": "synthetic",
        "experiment_reference": "ME-01-ME-02-2026-12-06; ME-03-2026-12-06; ME-04-2026-12-06",
        "feature_names": list(FEATURE_NAMES),
        "class_labels": list(model.classes_),
        "high_risk_threshold": 1.0,
        "sklearn_version": sklearn.__version__,
        "training_data_sha256": fingerprint,
        "training_rows": int(len(x_train)),
        "training_seed": 42,
        "dataset_seed": 2,
        "split_random_state": 42,
        "split_test_size": 0.2,
        "cv_folds": 5,
        "cv_random_state": 42,
        "selection_status": "provisional candidate from ME-01/02; final selection awaits ME-06",
        "threshold_policy": "temporary argmax default encoded by high_risk_threshold=1.0; threshold 0.35 remains exploratory",
        "model_config": _model_configuration(model),
        "preprocessing": [
            {"step": name, "class": type(step).__name__} for name, step in model.steps[:-1]
        ]
        if isinstance(model, Pipeline)
        else [],
        "holdout_usage": "training indices only; non-training CSV rows were skipped before parsing feature/label columns",
    }
    return export_model(model, metadata, output_dir=output_dir)
