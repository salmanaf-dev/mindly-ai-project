"""Only artifacts generated and reviewed by this team belong in MODEL_DIR."""

import hashlib
import json
import math
from functools import cache
from pathlib import Path
from threading import Lock

import joblib
import numpy as np
import pandas as pd
import sklearn

from shared.features import CLASS_LABELS, FEATURE_NAMES
from shared.schemas import validate_features

ARTIFACT_DIR = Path(__file__).resolve().parent / "artifacts"
_load_lock = Lock()


class ModelUnavailable(RuntimeError):
    pass


@cache
def _load_model(directory: Path):
    """One successful load per process/path. Restart server after replacing artifacts."""
    try:
        metadata = json.loads((directory / "metadata.json").read_text(encoding="utf-8"))
        for field in (
            "model_name",
            "model_version",
            "training_dataset_type",
            "experiment_reference",
        ):
            if not isinstance(metadata[field], str) or not metadata[field].strip():
                raise ValueError("Metadata wajib tidak lengkap.")
        if metadata["feature_names"] != list(FEATURE_NAMES):
            raise ValueError("Urutan fitur berbeda.")
        if metadata["sklearn_version"] != sklearn.__version__:
            raise ValueError("Versi scikit-learn berbeda.")
        threshold = metadata["high_risk_threshold"]
        if isinstance(threshold, bool) or not isinstance(threshold, (int, float)):
            raise ValueError("Threshold tidak valid.")
        if not math.isfinite(threshold) or not 0 <= threshold <= 1:
            raise ValueError("Threshold di luar rentang.")
        expected_model_hash = metadata.get("model_sha256")
        if expected_model_hash is not None:
            actual_model_hash = hashlib.sha256(
                (directory / "model.joblib").read_bytes()
            ).hexdigest()
            if not isinstance(expected_model_hash, str) or actual_model_hash != expected_model_hash:
                raise ValueError("Checksum model tidak cocok dengan metadata.")
        # joblib is executable serialization. This path must never accept user uploads.
        model = joblib.load(directory / "model.joblib")
        classes = list(model.classes_)
        if set(classes) != set(CLASS_LABELS) or len(classes) != 3:
            raise ValueError("Label kelas berbeda.")
        if metadata["class_labels"] != classes:
            raise ValueError("Label metadata tidak cocok dengan model.")
        return model, metadata
    except Exception as error:
        raise ModelUnavailable("Artefak model tidak tersedia atau tidak cocok.") from error


def load_model(directory: Path):
    # cache alone allows simultaneous first loads; serialize cache lookup and population.
    with _load_lock:
        return _load_model(Path(directory).resolve())


def predict_screening(features: dict, artifact_dir=ARTIFACT_DIR) -> dict:
    values = validate_features(features)
    model, metadata = load_model(Path(artifact_dir).resolve())
    classes = list(model.classes_)
    threshold = metadata["high_risk_threshold"]
    try:
        frame = pd.DataFrame([[values[key] for key in FEATURE_NAMES]], columns=FEATURE_NAMES)
        output = np.asarray(model.predict_proba(frame), dtype=float)
        if output.shape != (1, 3):
            raise ValueError("Bentuk probabilitas tidak valid.")
        probabilities = dict(zip(classes, output[0].tolist(), strict=True))
        if any(not math.isfinite(p) or not 0 <= p <= 1 for p in probabilities.values()):
            raise ValueError("Probabilitas tidak valid.")
        if not math.isclose(sum(probabilities.values()), 1.0, abs_tol=1e-6):
            raise ValueError("Jumlah probabilitas tidak valid.")
        # Contract: promote high at >= threshold; otherwise keep native argmax.
        category = (
            "tinggi"
            if probabilities["tinggi"] >= threshold
            else max(classes, key=probabilities.get)
        )
        return {
            "category": category,
            "probabilities": probabilities,
            "model_version": metadata["model_version"],
        }
    except Exception as error:
        raise ModelUnavailable("Artefak model tidak tersedia atau tidak cocok.") from error
