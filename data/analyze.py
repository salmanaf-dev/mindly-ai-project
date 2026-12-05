from __future__ import annotations

from pathlib import Path
import matplotlib
import matplotlib.pyplot as plt
import pandas as pd

matplotlib.use("Agg")

DEFAULT_CSV = Path("data/datasets/raw/kuesioner_stres.csv")
DEFAULT_OUTPUT_DIR = Path("reports/data")
DEFAULT_README_PATH = Path("data/README.md")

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

DATA_DICTIONARY = [
    ("id_responden", "string (UUID)", "UUID v4 unik", "ID anonim responden tanpa identitas pribadi."),
    ("jenis_kelamin", "string", "L, P", "Jenis kelamin untuk audit fairness."),
    ("semester", "int", "1 - 8", "Semester aktif mahasiswa."),
    ("beban_sks", "int", "12 - 24", "Jumlah SKS yang diambil."),
    ("jam_tidur", "float", "3.0 - 10.0", "Rata-rata jam tidur per hari."),
    ("jam_kerja", "int", "0 - 24", "Jam kerja mingguan."),
    ("jam_layar", "float", "1.0 - 16.0", "Rata-rata jam menatap layar per hari."),
    ("olahraga_per_minggu", "int", "0 - 5", "Frekuensi olahraga per minggu."),
    ("dukungan_sosial", "int", "1 - 5", "Skala dukungan sosial (1-5)."),
    ("ipk", "float", "1.50 - 4.00", "Indeks Prestasi Kumulatif."),
    ("risiko_stres", "string", "rendah, sedang, tinggi", "Label tingkat risiko stres mahasiswa."),
]


def _load_frame_if_needed(frame: pd.DataFrame | None = None, csv_path: Path = DEFAULT_CSV) -> pd.DataFrame:
    if frame is not None:
        return frame.copy()
    if not csv_path.exists():
        raise FileNotFoundError(
            f"Dataset {csv_path} belum ada. Jalankan dulu python -m data.generate."
        )
    return pd.read_csv(csv_path)


def _save_class_counts_chart(df: pd.DataFrame, out_dir: Path) -> Path:
    path = out_dir / "class_counts.png"
    order = ["rendah", "sedang", "tinggi"]
    counts = df["risiko_stres"].value_counts().reindex(order, fill_value=0)

    fig, ax = plt.subplots(figsize=(6, 4))
    counts.plot(kind="bar", ax=ax, color=["#2b8cbe", "#fdae6b", "#de2d26"])
    ax.set_title("Distribusi Kelas Risiko Stres")
    ax.set_xlabel("risiko_stres")
    ax.set_ylabel("Jumlah Responden")
    ax.set_xticklabels(order, rotation=0)
    plt.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def _save_feature_distributions_chart(df: pd.DataFrame, out_dir: Path) -> Path:
    path = out_dir / "feature_distributions.png"
    cols = [c for c in FEATURE_COLUMNS if c in df.columns]

    fig, axes = plt.subplots(2, 4, figsize=(14, 7))
    axes_flat = axes.flatten()
    for idx, col in enumerate(cols[:8]):
        ax = axes_flat[idx]
        ax.hist(df[col], bins=15, color="#4eb3d3", edgecolor="white")
        ax.set_title(col)
    for idx in range(len(cols), len(axes_flat)):
        axes_flat[idx].axis("off")

    plt.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def _save_factors_per_class_chart(df: pd.DataFrame, out_dir: Path) -> Path:
    path = out_dir / "factors_per_class.png"
    cols = [c for c in FEATURE_COLUMNS if c in df.columns]
    grouped = df.groupby("risiko_stres")[cols].mean()

    fig, ax = plt.subplots(figsize=(9, 4.5))
    grouped.T.plot(kind="bar", ax=ax)
    ax.set_title("Rata-rata Fitur per Kelas Risiko Stres")
    ax.set_xlabel("Fitur")
    ax.set_ylabel("Nilai Rata-rata")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def update_data_readme(
    df: pd.DataFrame,
    generated_files: list[Path],
    readme_path: Path = DEFAULT_README_PATH,
) -> Path:
    """Tulis ringkasan sumber, tipe data, seed, jumlah baris/kelas, dan kamus data ke data/README.md."""
    readme_path.parent.mkdir(parents=True, exist_ok=True)
    class_counts = df["risiko_stres"].value_counts().to_dict()
    class_props = df["risiko_stres"].value_counts(normalize=True).round(3).to_dict()
    sex_counts = df["jenis_kelamin"].value_counts().to_dict()

    lines = [
        "## Ringkasan EDA otomatis",
        "",
        "## Sumber, Tipe Data, dan Seed",
        "- **Sumber:** Data sintetis kuesioner mahasiswa (`data/generate.py` -> `data/datasets/raw/kuesioner_stres.csv`), tanpa data identitas pribadi (tanpa nama/NIM).",
        "- **Tipe Data:** Dataset tabular sintetis hasil simulasi distribusi dan rumus skor risiko stres.",
        "- **Seed:** `DATA_SEED = 2` (dengan UUID responden terpisah agar tidak memengaruhi *state* RNG).",
        f"- **Jumlah Baris:** `{len(df)}` baris (`{len(df.columns)}` kolom).",
        "",
        "## Jumlah per Kelas & Demografi",
        f"- **Jumlah per kelas (`risiko_stres`):** `{class_counts}`",
        f"- **Proporsi kelas (`risiko_stres`):** `{class_props}`",
        f"- **Jumlah jenis kelamin (`jenis_kelamin`):** `{sex_counts}`",
        "",
        "## Kamus Data",
        "| Kolom | Tipe Data | Rentang / Nilai | Keterangan |",
        "| --- | --- | --- | --- |",
    ]

    for col, dtype, bounds, desc in DATA_DICTIONARY:
        lines.append(f"| `{col}` | {dtype} | {bounds} | {desc} |")

    lines.extend(["", "## Grafik EDA Tersimpan"])
    for file_path in generated_files:
        lines.append(f"- `{file_path.as_posix()}`")

    start, end = "<!-- mindly-eda:start -->", "<!-- mindly-eda:end -->"
    summary = start + "\n" + "\n".join(lines) + "\n" + end
    original = readme_path.read_text(encoding="utf-8") if readme_path.exists() else ""
    if start not in original and end not in original:
        content = original + ("\n\n" if original else "") + summary + "\n"
    elif original.count(start) == original.count(end) == 1 and original.index(start) < original.index(end):
        before, _, rest = original.partition(start)
        _, _, after = rest.partition(end)
        content = before + summary + after
    else:
        raise ValueError("Penanda EDA di README tidak valid; file tidak diubah.")
    readme_path.write_text(content, encoding="utf-8")
    return readme_path


def generate_eda(
    frame: pd.DataFrame | None = None,
    output_dir: str | Path = DEFAULT_OUTPUT_DIR,
) -> dict:
    """Hasilkan grafik EDA di reports/data dan perbarui dokumentasi data/README.md."""
    df = _load_frame_if_needed(frame)
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    chart1 = _save_class_counts_chart(df, out_dir)
    chart2 = _save_feature_distributions_chart(df, out_dir)
    chart3 = _save_factors_per_class_chart(df, out_dir)
    saved_charts = [chart1, chart2, chart3]

    update_data_readme(df, saved_charts, DEFAULT_README_PATH)

    return {
        "rows": int(len(df)),
        "class_counts": df["risiko_stres"].value_counts().to_dict(),
        "charts": [p.as_posix() for p in saved_charts],
        "readme": DEFAULT_README_PATH.as_posix(),
    }


if __name__ == "__main__":
    df_raw = pd.read_csv(DEFAULT_CSV) if DEFAULT_CSV.exists() else None
    result = generate_eda(df_raw)
    print("EDA selesai dibuat:", result["charts"])
    print("Dokumentasi diperbarui di:", result["readme"])
