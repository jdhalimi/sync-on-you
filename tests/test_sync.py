import os
import time
from pathlib import Path

from sync_on_you.sync import compare_directories, sync_directories


def test_compare_directories_detects_missing_and_different_files(tmp_path):
    source = tmp_path / "source"
    destination = tmp_path / "destination"
    source.mkdir()
    destination.mkdir()

    (source / "new.txt").write_text("new content", encoding="utf-8")
    (source / "updated.txt").write_text("version 2", encoding="utf-8")
    (destination / "updated.txt").write_text("version 1", encoding="utf-8")

    report = compare_directories(source, destination)

    assert report["missing"] == ["new.txt"]
    assert "updated.txt" in report["to_update"]
    assert report["identical"] == []


def test_sync_copies_missing_and_updates_different_files(tmp_path):
    source = tmp_path / "source"
    destination = tmp_path / "destination"
    source.mkdir()
    destination.mkdir()

    (source / "new.txt").write_text("new content", encoding="utf-8")
    (source / "updated.txt").write_text("version 2", encoding="utf-8")
    (destination / "updated.txt").write_text("version 1", encoding="utf-8")

    report = sync_directories(source, destination, interactive=False, force=True)

    assert (destination / "new.txt").read_text(encoding="utf-8") == "new content"
    assert (destination / "updated.txt").read_text(encoding="utf-8") == "version 2"
    assert report["copied"] == ["new.txt"]
    assert "updated.txt" in report["updated"]


def test_sync_skips_identical_files(tmp_path):
    source = tmp_path / "source"
    destination = tmp_path / "destination"
    source.mkdir()
    destination.mkdir()

    target = source / "same.txt"
    target.write_text("same content", encoding="utf-8")
    (destination / "same.txt").write_text("same content", encoding="utf-8")

    report = sync_directories(source, destination, interactive=False, force=False)

    assert report["identical"] == ["same.txt"]
    assert not report["updated"]
    assert not report["copied"]


def test_sync_dry_run_does_not_write_files(tmp_path):
    source = tmp_path / "source"
    destination = tmp_path / "destination"
    source.mkdir()
    destination.mkdir()

    (source / "new.txt").write_text("new content", encoding="utf-8")
    (source / "updated.txt").write_text("version 2", encoding="utf-8")
    (destination / "updated.txt").write_text("version 1", encoding="utf-8")
    # La destination doit être plus ancienne que la source, sinon la protection
    # anti-conflit s'applique (mtime à la nanoseconde sur APFS/ext4).
    now = time.time()
    os.utime(destination / "updated.txt", (now - 1000, now - 1000))

    report = sync_directories(source, destination, interactive=False, force=False, dry_run=True)

    assert report["copied"] == []
    assert report["updated"] == []
    assert report["actions"] == ["would_copy:new.txt", "would_update:updated.txt"]
    assert not (destination / "new.txt").exists()
    assert (destination / "updated.txt").read_text(encoding="utf-8") == "version 1"


def test_sync_dry_run_summary_reports_pending_files(tmp_path, capsys):
    source = tmp_path / "source"
    destination = tmp_path / "destination"
    source.mkdir()
    destination.mkdir()

    (source / "new.txt").write_text("new content", encoding="utf-8")
    (source / "updated.txt").write_text("version 2", encoding="utf-8")
    (destination / "updated.txt").write_text("version 1", encoding="utf-8")
    # Idem : sans cela, "updated.txt" est classé en conflit (destination plus récente).
    now = time.time()
    os.utime(destination / "updated.txt", (now - 1000, now - 1000))

    sync_directories(source, destination, interactive=False, force=False, dry_run=True, summary=True)

    output = capsys.readouterr().out
    # Le résumé dry-run doit refléter les fichiers qui SERAIENT copiés/mis à jour,
    # pas les compteurs "copied"/"updated" qui restent toujours vides en dry-run.
    assert "À copier: 1" in output
    assert "à mettre à jour: 1" in output


def test_sync_report_does_not_duplicate_processed_files(tmp_path):
    source = tmp_path / "source"
    destination = tmp_path / "destination"
    source.mkdir()
    destination.mkdir()

    (source / "new.txt").write_text("new content", encoding="utf-8")

    report = sync_directories(source, destination, interactive=False, force=True)

    # Un fichier traité (copié) ne doit plus apparaître comme "manquant" dans le rapport final.
    assert report["missing"] == []
    assert report["copied"] == ["new.txt"]


def test_sync_skips_files_identical_in_content_but_different_mtime(tmp_path):
    source = tmp_path / "source"
    destination = tmp_path / "destination"
    source.mkdir()
    destination.mkdir()

    (source / "same.txt").write_text("identical content", encoding="utf-8")
    (destination / "same.txt").write_text("identical content", encoding="utf-8")
    # Même contenu, mais date de modification différente.
    os.utime(source / "same.txt", (time.time(), time.time() - 100000))

    report = sync_directories(source, destination, interactive=False, force=True)

    assert report["updated"] == []
    assert report["identical"] == ["same.txt"]


def test_compare_directories_records_error_for_unreadable_file_without_crashing(tmp_path, monkeypatch):
    source = tmp_path / "source"
    destination = tmp_path / "destination"
    source.mkdir()
    destination.mkdir()

    (source / "broken.txt").write_text("content", encoding="utf-8")
    (destination / "broken.txt").write_text("different", encoding="utf-8")
    (source / "ok.txt").write_text("fine", encoding="utf-8")
    (destination / "ok.txt").write_text("fine", encoding="utf-8")

    import sync_on_you.sync as sync_module

    original_sha256 = sync_module._sha256

    def flaky_sha256(path):
        if path.name == "broken.txt":
            raise PermissionError("simulated read failure")
        return original_sha256(path)

    monkeypatch.setattr(sync_module, "_sha256", flaky_sha256)

    report = compare_directories(source, destination)

    assert any("broken.txt" in error for error in report["errors"])
    # ok.txt doit être classé normalement (identique ou à mettre à jour selon le mtime
    # du système de fichiers), et surtout pas en erreur à cause de broken.txt.
    assert not any("ok.txt" in error for error in report["errors"])
    assert "ok.txt" in report["identical"] or "ok.txt" in report["to_update"]


def test_sync_verbose_prints_each_processed_file(tmp_path, capsys):
    source = tmp_path / "source"
    destination = tmp_path / "destination"
    source.mkdir()
    destination.mkdir()

    (source / "new.txt").write_text("new content", encoding="utf-8")
    (source / "same.txt").write_text("same content", encoding="utf-8")
    (destination / "same.txt").write_text("same content", encoding="utf-8")

    sync_directories(source, destination, force=True, verbose=True, summary=False)

    output = capsys.readouterr().out
    assert "[copié] new.txt" in output
    assert "same.txt" in output


def test_sync_quiet_by_default(tmp_path, capsys):
    source = tmp_path / "source"
    destination = tmp_path / "destination"
    source.mkdir()
    destination.mkdir()

    (source / "new.txt").write_text("new content", encoding="utf-8")

    sync_directories(source, destination, force=True, summary=False)

    assert capsys.readouterr().out == ""


def test_sync_does_not_overwrite_when_destination_is_newer(tmp_path):
    source = tmp_path / "source"
    destination = tmp_path / "destination"
    source.mkdir()
    destination.mkdir()

    (source / "conflict.txt").write_text("source version", encoding="utf-8")
    (destination / "conflict.txt").write_text("destination version (newer)", encoding="utf-8")

    now = time.time()
    os.utime(source / "conflict.txt", (now - 1000, now - 1000))
    os.utime(destination / "conflict.txt", (now, now))

    report = sync_directories(source, destination, force=False, interactive=False)

    assert report["updated"] == []
    assert "conflict.txt" in report["skipped"]
    assert (destination / "conflict.txt").read_text(encoding="utf-8") == "destination version (newer)"


def test_sync_force_overwrites_even_when_destination_is_newer(tmp_path):
    source = tmp_path / "source"
    destination = tmp_path / "destination"
    source.mkdir()
    destination.mkdir()

    (source / "conflict.txt").write_text("source version", encoding="utf-8")
    (destination / "conflict.txt").write_text("destination version (newer)", encoding="utf-8")

    now = time.time()
    os.utime(source / "conflict.txt", (now - 1000, now - 1000))
    os.utime(destination / "conflict.txt", (now, now))

    report = sync_directories(source, destination, force=True)

    assert "conflict.txt" in report["updated"]
    assert (destination / "conflict.txt").read_text(encoding="utf-8") == "source version"
