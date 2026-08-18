import sys

from sync_on_you.cli import main


def _run_cli(args, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["sync-on-you", *args])
    return main()


def test_html_report_stays_html_after_sync(tmp_path, monkeypatch):
    source = tmp_path / "source"
    destination = tmp_path / "destination"
    source.mkdir()
    destination.mkdir()
    (source / "new.txt").write_text("hello", encoding="utf-8")

    report_path = tmp_path / "report.html"
    exit_code = _run_cli(
        [
            "--source", str(source),
            "--destination", str(destination),
            "--force",
            "--report", str(report_path),
        ],
        monkeypatch,
    )

    assert exit_code == 0
    content = report_path.read_text(encoding="utf-8")
    assert content.startswith("<html>")
    assert "new.txt" in content


def test_strict_flag_is_accepted_and_succeeds_without_errors(tmp_path, monkeypatch):
    source = tmp_path / "source"
    destination = tmp_path / "destination"
    source.mkdir()
    destination.mkdir()
    (source / "new.txt").write_text("hello", encoding="utf-8")

    exit_code = _run_cli(
        [
            "--source", str(source),
            "--destination", str(destination),
            "--force",
            "--strict",
        ],
        monkeypatch,
    )

    assert exit_code == 0
