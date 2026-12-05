import pytest
import pandas as pd
from pathlib import Path
from uuid import UUID

from shared.features import FEATURE_NAMES, FEATURES
from shared.schemas import parse_screening
from data.generate import generate_dataset, validate_dataset
from data.analyze import update_data_readme, generate_eda


def test_order_and_excluded_audit_features():
    assert FEATURE_NAMES == (
        "semester",
        "beban_sks",
        "jam_tidur",
        "jam_kerja",
        "jam_layar",
        "olahraga_per_minggu",
        "dukungan_sosial",
        "ipk",
    )
    assert "jenis_kelamin" not in FEATURE_NAMES
    assert "id_responden" not in FEATURE_NAMES


@pytest.mark.parametrize("bound", [1, 2])
def test_boundaries(bound):
    features = {name: spec[bound] for name, spec in FEATURES.items()}
    assert parse_screening(features | {"consent": True}) == features


@pytest.mark.parametrize("value", [True, "4", None, float("nan"), float("inf"), -1, 2.5])
def test_invalid_integer(payload, value):
    payload["semester"] = value
    with pytest.raises(ValueError):
        parse_screening(payload)


@pytest.fixture
def dataset():
    return pd.read_csv(Path(__file__).resolve().parents[1] / "data/datasets/raw/kuesioner_stres.csv")


def test_generated_data_matches_reviewed_csv(dataset, tmp_path):
    generated = generate_dataset(tmp_path / "data.csv")
    pd.testing.assert_frame_equal(generated.drop(columns="id_responden"), dataset.drop(columns="id_responden"))
    assert generated["id_responden"].is_unique
    assert all(UUID(value).version == 4 for value in generated["id_responden"])
    assert generated["risiko_stres"].value_counts().to_dict() == {"rendah": 335, "sedang": 311, "tinggi": 154}


@pytest.mark.parametrize("column", [name for name, spec in FEATURES.items() if spec[0] is int])
@pytest.mark.parametrize("value", [2.5, True, "4"])
def test_dataset_rejects_invalid_integer(dataset, column, value):
    dataset[column] = dataset[column].astype(object)
    dataset.loc[0, column] = value
    with pytest.raises(ValueError, match=column):
        validate_dataset(dataset)


@pytest.mark.parametrize("case", ["missing", "extra", "duplicate_id", "label", "sex", "nan", "range"])
def test_dataset_rejects_invalid_schema(dataset, case):
    dataset.index = [f"row-{i}" for i in range(len(dataset))]
    if case == "missing":
        dataset = dataset.drop(columns="ipk")
    elif case == "extra":
        dataset["nama"] = "synthetic"
    elif case == "duplicate_id":
        dataset.loc["row-1", "id_responden"] = dataset.loc["row-0", "id_responden"]
    else:
        column, value = {"label": ("risiko_stres", "invalid"), "sex": ("jenis_kelamin", "invalid"), "nan": ("ipk", float("nan")), "range": ("jam_tidur", 30)}[case]
        dataset.loc["row-0", column] = value
    with pytest.raises(ValueError, match="validate_dataset:"):
        validate_dataset(dataset)


def test_readme_preserves_manual_sections_and_updates_summary(dataset, tmp_path):
    path = tmp_path / "README.md"
    prefix = "# Manual\n\nAturan split dan privasi.\n"
    suffix = "\n## Catatan setelah EDA\nJangan hapus.\n"
    path.write_text(prefix, encoding="utf-8")
    update_data_readme(dataset, [], path)
    path.write_text(path.read_text(encoding="utf-8") + suffix, encoding="utf-8")
    changed = dataset.copy()
    changed["risiko_stres"] = "rendah"
    update_data_readme(changed, [], path)
    result = path.read_text(encoding="utf-8")
    assert result.startswith(prefix)
    assert result.endswith(suffix)
    assert result.count("<!-- mindly-eda:start -->") == 1
    assert "{'rendah': 800}" in result
    assert "'tinggi': 154" not in result


@pytest.mark.parametrize("content", ["<!-- mindly-eda:start -->", "<!-- mindly-eda:end -->", "<!-- mindly-eda:end --><!-- mindly-eda:start -->", "<!-- mindly-eda:start --><!-- mindly-eda:start --><!-- mindly-eda:end -->"])
def test_invalid_readme_markers_leave_file_unchanged(dataset, tmp_path, content):
    path = tmp_path / "README.md"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(ValueError, match="Penanda EDA"):
        update_data_readme(dataset, [], path)
    assert path.read_text(encoding="utf-8") == content


def test_eda_writes_charts_without_removing_notes(dataset, tmp_path, monkeypatch):
    path = tmp_path / "README.md"
    path.write_text("Catatan manual.\n", encoding="utf-8")
    monkeypatch.setattr("data.analyze.DEFAULT_README_PATH", path)
    result = generate_eda(dataset, tmp_path / "charts")
    assert result["rows"] == 800
    assert len(result["charts"]) == 3
    assert all(Path(chart).is_file() for chart in result["charts"])
    assert path.read_text(encoding="utf-8").startswith("Catatan manual.\n")
