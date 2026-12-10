import csv
import json

from py_csv_stream_etl import cast_value, read_csv_records, run_etl, transform_records
from py_csv_stream_etl.cli import main


def test_casts():
    assert cast_value("42", "int") == 42
    assert cast_value("2.5", "float") == 2.5
    assert cast_value("yes", "bool") is True
    assert cast_value("", "int") is None


def test_transform_pipeline():
    records = [
        {"id": "1", "name": "Ada", "active": "true"},
        {"id": "2", "name": "Bob", "active": "false"},
    ]
    out = list(
        transform_records(
            records,
            select=["id", "full_name"],
            rename={"name": "full_name"},
            where={"active": "true"},
            casts={"id": "int"},
        )
    )
    assert out == [{"id": 1, "full_name": "Ada"}]


def test_read_is_lazy(tmp_path):
    path = tmp_path / "rows.csv"
    path.write_text("id\n1\n2\n")
    iterator = read_csv_records(path)
    assert iter(iterator) is iterator
    assert next(iterator) == {"id": "1"}


def test_run_etl_csv_to_jsonl(tmp_path):
    source = tmp_path / "in.csv"
    source.write_text("id,name\n1,Ada\n2,Bob\n")
    output = tmp_path / "out.jsonl"
    count = run_etl(source, output, output_format="jsonl", casts={"id": "int"})
    assert count == 2
    assert json.loads(output.read_text().splitlines()[0]) == {"id": 1, "name": "Ada"}


def test_cli(tmp_path, capsys):
    source = tmp_path / "in.csv"
    source.write_text("id,active\n1,true\n2,false\n")
    output = tmp_path / "out.csv"
    code = main(
        [
            str(source),
            str(output),
            "--where",
            "active=true",
            "--cast",
            "id=int",
            "--select",
            "id",
        ]
    )
    assert code == 0
    assert json.loads(capsys.readouterr().out)["rows"] == 1
    with output.open(newline="") as handle:
        assert list(csv.DictReader(handle)) == [{"id": "1"}]
