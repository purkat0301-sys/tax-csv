import json
from pathlib import Path
from tax_csv.cli import main

EX = Path(__file__).resolve().parents[1] / "examples"


def test_clean():
    assert main([str(EX / "lines-clean.csv")]) == 0


def test_messy(capsys):
    assert main([str(EX / "lines.csv"), "--format", "json"]) == 1
    data = json.loads(capsys.readouterr().out)
    assert data["summary"]["errors"] >= 1


def test_missing():
    assert main(["/no/lines.csv"]) == 2
