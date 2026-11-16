from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "ergovision"


def test_pipeline_does_not_persist_frames():
    banned = ("imwrite", "VideoWriter", "imencode")
    for path in ROOT.rglob("*.py"):
        text = path.read_text()
        for token in banned:
            assert token not in text, f"{path.name} menciona {token}"
