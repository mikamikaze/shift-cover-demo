"""No code under app/ may read data/answer_key.json. Only tests/ and scripts/measure_*.py may."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_no_file_under_app_mentions_the_answer_key():
    offenders = [p for p in (ROOT / "app").rglob("*") if p.is_file() and "answer_key" in p.read_text(encoding="utf-8", errors="ignore")]
    assert offenders == []


def test_only_measure_scripts_read_the_answer_key():
    offenders = [p.name for p in (ROOT / "scripts").glob("*.py")
                 if "answer_key" in p.read_text(encoding="utf-8") and not p.name.startswith("measure_")
                 and p.name != "generate_data.py"]
    assert offenders == []
