import pytest

from ai.ml.evaluate import audit_high_risk_recall
from data.preprocess import split_dataset
from shared.features import FEATURE_NAMES, FEATURES


def test_split_preserves_fairness_indices():
    import pandas as pd

    frame = pd.DataFrame({name: [spec[1]] * 30 for name, spec in FEATURES.items()})
    frame["risiko_stres"] = ["rendah", "sedang", "tinggi"] * 10
    frame["jenis_kelamin"] = ["L", "P"] * 15
    x_train, x_test, y_train, y_test = split_dataset(frame)
    assert len(x_train) == 24 and len(x_test) == 6
    assert set(x_train.index).isdisjoint(x_test.index)
    assert list(x_train.columns) == list(FEATURE_NAMES)
    assert y_test.value_counts().to_dict() == {"rendah": 2, "sedang": 2, "tinggi": 2}
    assert x_train.index.equals(y_train.index)


def test_audit_high_risk_recall_normal_groups():
    y_true = ["tinggi", "tinggi", "sedang", "rendah", "tinggi", "rendah"]
    y_pred = ["tinggi", "sedang", "sedang", "rendah", "tinggi", "tinggi"]
    offline_gender = ["L", "L", "L", "P", "P", "P"]

    result = audit_high_risk_recall(y_true, y_pred, offline_gender)

    assert result["target_class"] == "tinggi"
    assert result["groups"]["L"]["n_group"] == 3
    assert result["groups"]["L"]["n_high"] == 2
    assert result["groups"]["L"]["recall_tinggi"] == pytest.approx(0.5)
    assert result["groups"]["L"]["status"] == "defined"

    assert result["groups"]["P"]["n_group"] == 3
    assert result["groups"]["P"]["n_high"] == 1
    assert result["groups"]["P"]["recall_tinggi"] == pytest.approx(1.0)
    assert result["groups"]["P"]["status"] == "defined"

    assert result["disparity_abs"] == pytest.approx(0.5)
    assert result["disparity_ratio"] == pytest.approx(0.5)


def test_audit_high_risk_recall_zero_positive_undefined():
    y_true = ["tinggi", "sedang", "rendah", "rendah"]
    y_pred = ["tinggi", "sedang", "rendah", "rendah"]
    offline_gender = ["L", "L", "P", "P"]

    result = audit_high_risk_recall(y_true, y_pred, offline_gender)

    assert result["groups"]["P"]["n_high"] == 0
    assert result["groups"]["P"]["recall_tinggi"] is None
    assert result["groups"]["P"]["status"] == "undefined_no_positive"
    assert result["disparity_abs"] is None
    assert result["disparity_ratio"] is None


def test_audit_high_risk_recall_invalid_inputs():
    with pytest.raises(ValueError):
        audit_high_risk_recall(["tinggi"], ["tinggi", "rendah"], ["L", "P"])

    with pytest.raises(ValueError):
        audit_high_risk_recall(["tinggi", "rendah"], ["tinggi", "rendah"], ["L", "X"])