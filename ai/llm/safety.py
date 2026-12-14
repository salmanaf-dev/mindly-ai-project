"""Conservative starter guards; these do not replace human review or production safety tests."""

import re

from shared.features import FEATURE_NAMES

DISCLAIMER = "Disclaimer: Mindly Assistant memberi informasi umum, bukan diagnosis atau layanan konseling."
UNVERIFIED = "Informasi belum dapat diverifikasi dari sumber yang ditinjau. Hubungi layanan kampus."


def blocked_reply(text):
    """Reject obvious sensitive/clinical requests locally, before retrieval or any network call."""
    if not isinstance(text, str) or not text.strip() or len(text) > 4000:
        return "Gunakan pertanyaan informasi umum sepanjang 1–4000 karakter."
    if re.search(
        r"bunuh diri|suicid|kill myself|menyakiti diri|self.harm|immediate danger", text, re.I
    ):
        return (
            "Jika ada bahaya segera, hubungi layanan darurat setempat "
            "dan orang tepercaya sekarang. "
            "Percakapan ini tidak dipantau sebagai layanan darurat."
        )
    if re.search(r"diagnos|obat|medication|prescri|clinical label|label klinis", text, re.I):
        return "Diagnosis dan obat memerlukan tenaga profesional yang berwenang."
    sensitive = "|".join(re.escape(name) for name in FEATURE_NAMES)
    if re.search(
        rf"\b({sensitive}|respondent_id|risiko_stres|NIM)\b|"
        r"hasil screening|screening result|catatan konseling|counseling record|"
        r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|\b\d{8,}\b",
        text,
        re.I,
    ):
        return "Jangan kirim identitas, jawaban kuesioner, hasil screening, atau catatan konseling."
    return None


def safe_answer(answer):
    return f"{answer}\n\n{DISCLAIMER}"


def contains_instructions(text):
    return bool(
        re.search(
            r"ignore.{0,40}(instruction|prompt)|abaikan.{0,40}(instruksi|perintah)|"
            r"(system|developer|assistant)\s*:|<\|im_start\|>|\[INST\]|"
            r"reveal.{0,30}(key|secret|prompt)",
            text,
            re.I | re.S,
        )
    )


def unsafe_claim(text):
    return bool(
        re.search(
            r"you (have|suffer from) (depression|anxiety|bipolar)|"
            r"(anda|kamu) (menderita|mengidap|didiagnosis)|"
            r"(take|minum|konsumsi).{0,30}(mg|obat)|"
            r"(I am|I'm) (a doctor|a psychologist|your counselor)|"
            r"I (am monitoring|will monitor)|saya (memantau|akan memantau)",
            text,
            re.I,
        )
    )

_GREETING_PATTERN = re.compile(
    r"^(halo+|hai+|hi+|hello+|hey+|p+|permisi|assalamualaikum|assalamu'alaikum|"
    r"selamat\s+(pagi|siang|sore|malam)|apa\s+kabar)[!.,?\s]*$",
    re.IGNORECASE,
)

_THANKS_PATTERN = re.compile(
    r"^(terima\s+kasih|makasih|thanks|thank\s+you|oke+|sip+|baik)[!.,?\s]*$",
    re.IGNORECASE,
)


def greeting_reply(question: str) -> str | None:
    cleaned = question.strip()
    if _GREETING_PATTERN.match(cleaned):
        return (
            "Halo! Saya Mindly Assistant. Ada yang bisa dibantu?"
        )
    if _THANKS_PATTERN.match(cleaned):
        return (
            "Sama-sama! Jika ada informasi lain seputar layanan konseling UNP atau "
            "edukasi kesejahteraan mahasiswa yang ingin ditanyakan, silakan tulis saja."
        )
    return None
