from pathlib import Path
import uuid
import numpy as np
import pandas as pd

ROWS = 800
DATA_SEED = 2

EXPECTED_COLUMNS = [
    "id_responden",
    "jenis_kelamin",
    "semester",
    "beban_sks",
    "jam_tidur",
    "jam_kerja",
    "jam_layar",
    "olahraga_per_minggu",
    "dukungan_sosial",
    "ipk",
    "risiko_stres",
]

FEATURE_COLUMNS = [
    "semester",
    "beban_sks",
    "jam_tidur",
    "jam_kerja",
    "jam_layar",
    "olahraga_per_minggu",
    "dukungan_sosial",
    "ipk",
]

FORBIDDEN_COLUMNS = {
    "nama",
    "nim",
    "email",
    "telepon",
    "no_hp",
    "hp",
    "alamat",
}

VALID_SEX = {"L", "P"}
VALID_LABELS = {"rendah", "sedang", "tinggi"}

NUMERIC_BOUNDS = {
    "semester": (1, 8),
    "beban_sks": (12, 24),
    "jam_tidur": (3.0, 10.0),
    "jam_kerja": (0, 24),
    "jam_layar": (1.0, 16.0),
    "olahraga_per_minggu": (0, 5),
    "dukungan_sosial": (1, 5),
    "ipk": (1.5, 4.0),
}


def _try_shared_validator(frame: pd.DataFrame) -> None:
    """Panggil validator bersama di folder shared jika tersedia."""
    try:
        import shared  # type: ignore

        for fn_name in ("validate_features", "validate_schema", "validate_input"):
            fn = getattr(shared, fn_name, None)
            if callable(fn):
                fn(frame[FEATURE_COLUMNS])
                return
    except ImportError:
        return


def validate_dataset(frame: pd.DataFrame) -> pd.DataFrame:
    """Validasi skema, jumlah baris, ID unik, label, rentang fitur, dan bebas identitas."""
    if not isinstance(frame, pd.DataFrame):
        raise ValueError("validate_dataset: input harus berupa pandas DataFrame.")

    if len(frame) != ROWS:
        raise ValueError(
            f"validate_dataset: jumlah baris harus {ROWS}, tetapi ditemukan {len(frame)}."
        )

    lower_cols = {col.lower(): col for col in frame.columns}
    forbidden_found = [
        lower_cols[name] for name in FORBIDDEN_COLUMNS if name in lower_cols
    ]
    if forbidden_found:
        raise ValueError(
            f"validate_dataset: ditemukan kolom identitas terlarang: {forbidden_found}."
        )

    missing_cols = [col for col in EXPECTED_COLUMNS if col not in frame.columns]
    if missing_cols:
        raise ValueError(f"validate_dataset: kolom wajib hilang: {missing_cols}.")

    extra_cols = [col for col in frame.columns if col not in EXPECTED_COLUMNS]
    if extra_cols:
        raise ValueError(f"validate_dataset: kolom ekstra tidak diizinkan: {extra_cols}.")

    na_mask = frame[EXPECTED_COLUMNS].isna()
    if na_mask.any().any():
        row_idx, col_idx = np.where(na_mask.to_numpy())
        bad_row = int(frame.index[int(row_idx[0])])
        bad_col = EXPECTED_COLUMNS[int(col_idx[0])]
        raise ValueError(
            f"validate_dataset: nilai kosong/NaN pada baris {bad_row}, kolom '{bad_col}'."
        )

    id_series = frame["id_responden"].astype(str)
    empty_ids = id_series.str.strip().eq("")
    if empty_ids.any():
        bad_row = int(frame.index[empty_ids][0])
        raise ValueError(
            f"validate_dataset: id_responden kosong pada baris {bad_row}, kolom 'id_responden'."
        )

    duplicate_ids = id_series.duplicated(keep="first")
    if duplicate_ids.any():
        bad_row = int(frame.index[duplicate_ids][0])
        bad_val = id_series.loc[bad_row]
        raise ValueError(
            f"validate_dataset: id_responden duplikat '{bad_val}' pada baris {bad_row}, kolom 'id_responden'."
        )

    invalid_sex = ~frame["jenis_kelamin"].isin(VALID_SEX)
    if invalid_sex.any():
        bad_row = int(frame.index[invalid_sex][0])
        bad_val = frame.loc[bad_row, "jenis_kelamin"]
        raise ValueError(
            f"validate_dataset: nilai '{bad_val}' tidak valid pada baris {bad_row}, kolom 'jenis_kelamin' (harus 'L' atau 'P')."
        )

    invalid_label = ~frame["risiko_stres"].isin(VALID_LABELS)
    if invalid_label.any():
        bad_row = int(frame.index[invalid_label][0])
        bad_val = frame.loc[bad_row, "risiko_stres"]
        raise ValueError(
            f"validate_dataset: label '{bad_val}' tidak valid pada baris {bad_row}, kolom 'risiko_stres' (harus 'rendah', 'sedang', atau 'tinggi')."
        )

    for col, (min_val, max_val) in NUMERIC_BOUNDS.items():
        numeric_col = pd.to_numeric(frame[col], errors="coerce")
        nan_after_cast = numeric_col.isna() & ~frame[col].isna()
        if nan_after_cast.any():
            bad_row = int(frame.index[nan_after_cast][0])
            bad_val = frame.loc[bad_row, col]
            raise ValueError(
                f"validate_dataset: nilai non-angka '{bad_val}' pada baris {bad_row}, kolom '{col}'."
            )

        out_of_range = (numeric_col < min_val) | (numeric_col > max_val)
        if out_of_range.any():
            bad_row = int(frame.index[out_of_range][0])
            bad_val = numeric_col.loc[bad_row]
            raise ValueError(
                f"validate_dataset: nilai {bad_val} di luar rentang [{min_val}, {max_val}] pada baris {bad_row}, kolom '{col}'."
            )

    _try_shared_validator(frame)
    return frame[EXPECTED_COLUMNS].copy()


def generate_dataset(
    output: str | Path = "data/datasets/raw/kuesioner_stres.csv",
) -> pd.DataFrame:
    """Bangkitkan 800 data kuesioner sintetis (seed=2) dengan UUID independen dan validasi."""
    rng = np.random.default_rng(DATA_SEED)

    jk = rng.choice(["L", "P"], ROWS)
    semester = rng.integers(1, 9, ROWS)
    beban_sks = rng.integers(12, 25, ROWS)
    jam_tidur = rng.normal(6.5, 1.2, ROWS).clip(3, 10).round(1)
    jam_kerja = rng.choice([0, 0, 0, 8, 16, 24], ROWS)
    jam_layar = rng.normal(7, 2.5, ROWS).clip(1, 16).round(1)
    olahraga_per_minggu = rng.integers(0, 6, ROWS)
    dukungan_sosial = rng.integers(1, 6, ROWS)
    ipk = rng.normal(3.2, 0.4, ROWS).clip(1.5, 4).round(2)

    skor = (
        0.18 * (beban_sks - 18)
        - 0.8 * (jam_tidur - 6.5)
        + 0.05 * jam_kerja
        + 0.12 * (jam_layar - 7)
        - 0.25 * (olahraga_per_minggu - 2)
        - 0.45 * (dukungan_sosial - 3)
        - 0.8 * (ipk - 3.2)
        + rng.normal(0, 0.9, ROWS)
    )
    risiko_stres = np.select(
        [skor > 1.9, skor > 0.1],
        ["tinggi", "sedang"],
        "rendah",
    )

    # UUID dibuat terpisah agar tidak memengaruhi state RNG NumPy
    id_responden = [str(uuid.uuid4()) for _ in range(ROWS)]

    frame = pd.DataFrame(
        {
            "id_responden": id_responden,
            "jenis_kelamin": jk,
            "semester": semester,
            "beban_sks": beban_sks,
            "jam_tidur": jam_tidur,
            "jam_kerja": jam_kerja,
            "jam_layar": jam_layar,
            "olahraga_per_minggu": olahraga_per_minggu,
            "dukungan_sosial": dukungan_sosial,
            "ipk": ipk,
            "risiko_stres": risiko_stres,
        }
    )

    validated = validate_dataset(frame)

    output_path = Path(output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    validated.to_csv(output_path, index=False)
    return validated


if __name__ == "__main__":
    df = generate_dataset()
    print(f"Berhasil membuat {len(df)} baris di data/datasets/raw/kuesioner_stres.csv")
    print(df["risiko_stres"].value_counts(normalize=True).round(3))