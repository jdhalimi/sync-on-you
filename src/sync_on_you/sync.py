from __future__ import annotations

import hashlib
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class SyncDecision:
    action: str
    relative_path: str
    reason: str = ""


@dataclass
class SyncReport:
    missing: list[str] = field(default_factory=list)
    to_update: list[str] = field(default_factory=list)
    identical: list[str] = field(default_factory=list)
    copied: list[str] = field(default_factory=list)
    updated: list[str] = field(default_factory=list)
    skipped: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    actions: list[str] = field(default_factory=list)
    decisions: list[SyncDecision] = field(default_factory=list)

    def as_dict(self) -> dict[str, Any]:
        return {
            "missing": self.missing,
            "to_update": self.to_update,
            "identical": self.identical,
            "copied": self.copied,
            "updated": self.updated,
            "skipped": self.skipped,
            "errors": self.errors,
            "actions": self.actions,
            "decisions": [
                {"action": item.action, "relative_path": item.relative_path, "reason": item.reason}
                for item in self.decisions
            ],
        }


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _file_signature(path: Path) -> tuple[int, float, str]:
    stat = path.stat()
    return stat.st_size, stat.st_mtime, _sha256(path)


def compare_directories(
    source: str | Path,
    destination: str | Path,
    *,
    create_destination: bool = True,
) -> dict[str, Any]:
    source_path = Path(source).resolve()
    destination_path = Path(destination).resolve()

    if not source_path.exists() or not source_path.is_dir():
        raise FileNotFoundError(f"Le répertoire source est introuvable : {source_path}")
    if not destination_path.exists():
        if create_destination:
            destination_path.mkdir(parents=True, exist_ok=True)
    elif not destination_path.is_dir():
        raise NotADirectoryError(f"La destination n'est pas un répertoire : {destination_path}")

    report = SyncReport()
    source_files = set()

    for file_path in sorted(source_path.rglob("*")):
        if file_path.is_dir():
            continue
        relative = file_path.relative_to(source_path).as_posix()
        source_files.add(relative)
        dest_path = destination_path / relative
        if not dest_path.exists():
            report.missing.append(relative)
            report.decisions.append(SyncDecision("copy", relative, "fichier absent dans la destination"))
            continue
        if not dest_path.is_file():
            report.errors.append(f"Le chemin de destination n'est pas un fichier : {relative}")
            report.decisions.append(SyncDecision("skip", relative, "destination n'est pas un fichier"))
            continue

        try:
            src_size, src_mtime, src_hash = _file_signature(file_path)
            dst_size, dst_mtime, dst_hash = _file_signature(dest_path)
        except OSError as exc:
            report.errors.append(f"{relative}: {exc}")
            report.decisions.append(SyncDecision("error", relative, str(exc)))
            continue

        if src_size == dst_size and src_mtime == dst_mtime and src_hash == dst_hash:
            report.identical.append(relative)
            report.decisions.append(SyncDecision("keep", relative, "identique"))
        else:
            report.to_update.append(relative)
            report.decisions.append(
                SyncDecision("update", relative, "taille/date/checksum différents")
            )

    for file in sorted(destination_path.rglob("*")):
        if file.is_dir():
            continue
        relative = file.relative_to(destination_path).as_posix()
        if relative not in source_files:
            report.skipped.append(relative)
            report.decisions.append(SyncDecision("skip", relative, "fichier absent dans la source"))

    return report.as_dict()


_ACTION_LABELS = {
    "copy": "copié",
    "update": "mis à jour",
    "keep": "identique",
    "skip": "ignoré",
    "error": "erreur",
    "would_copy": "à copier",
    "would_update": "à mettre à jour",
}


def _record(report: SyncReport, verbose: bool, action: str, relative_path: str, reason: str = "") -> None:
    report.decisions.append(SyncDecision(action, relative_path, reason))
    if verbose:
        label = _ACTION_LABELS.get(action, action)
        suffix = f" ({reason})" if reason else ""
        print(f"[{label}] {relative_path}{suffix}")


def _copy_file(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def _prompt_user(relative_path: str, action: str) -> bool:
    while True:
        choice = input(f"{action} {relative_path}? [Y/n/s] : ").strip().lower()
        if choice in {"", "y", "yes"}:
            return True
        if choice in {"n", "no"}:
            return False
        if choice in {"s", "skip"}:
            return False
        print("Choix invalide. Répondez par Y, N ou S.")


def sync_directories(
    source: str | Path,
    destination: str | Path,
    *,
    interactive: bool = False,
    force: bool = False,
    summary: bool = True,
    dry_run: bool = False,
    verbose: bool = False,
) -> dict[str, Any]:
    source_path = Path(source).resolve()
    destination_path = Path(destination).resolve()

    if not source_path.exists() or not source_path.is_dir():
        raise FileNotFoundError(f"Le répertoire source est introuvable : {source_path}")
    if destination_path.exists() and not destination_path.is_dir():
        raise NotADirectoryError(f"La destination n'est pas un répertoire : {destination_path}")

    if dry_run and not destination_path.exists():
        comparison = compare_directories(source_path, destination_path, create_destination=False)
    else:
        if not destination_path.exists():
            destination_path.mkdir(parents=True, exist_ok=True)
        comparison = compare_directories(source_path, destination_path)

    report = SyncReport()

    for relative in comparison["missing"]:
        src_file = source_path / relative
        dst_file = destination_path / relative
        if interactive and not force:
            if not _prompt_user(relative, "Copier"):
                report.skipped.append(relative)
                report.actions.append(f"skip:{relative}")
                _record(report, verbose, "skip", relative, "confirmation négative")
                continue
        if dry_run:
            report.missing.append(relative)
            report.actions.append(f"would_copy:{relative}")
            _record(report, verbose, "would_copy", relative, "simulation dry-run")
            continue
        try:
            _copy_file(src_file, dst_file)
            report.copied.append(relative)
            report.actions.append(f"copy:{relative}")
            _record(report, verbose, "copy", relative, "copié")
        except Exception as exc:  # pragma: no cover - dépendant du système
            report.errors.append(f"{relative}: {exc}")
            _record(report, verbose, "error", relative, str(exc))

    for relative in comparison["to_update"]:
        src_file = source_path / relative
        dst_file = destination_path / relative
        try:
            src_size, src_mtime, src_hash = _file_signature(src_file)
            dst_size, dst_mtime, dst_hash = _file_signature(dst_file)
        except OSError as exc:
            report.errors.append(f"{relative}: {exc}")
            _record(report, verbose, "error", relative, str(exc))
            continue

        if src_hash == dst_hash:
            report.identical.append(relative)
            report.actions.append(f"keep:{relative}")
            _record(report, verbose, "keep", relative, "même contenu, date différente")
            continue

        if not force and dst_mtime > src_mtime:
            report.skipped.append(relative)
            report.actions.append(f"skip:{relative}")
            _record(report, verbose, "skip", relative, "destination plus récente (conflit)")
            continue

        if interactive and not force:
            prompt = "Remplacer" if dst_file.exists() else "Copier"
            if not _prompt_user(relative, prompt):
                report.skipped.append(relative)
                report.actions.append(f"skip:{relative}")
                _record(report, verbose, "skip", relative, "confirmation négative")
                continue

        if dry_run:
            report.to_update.append(relative)
            report.actions.append(f"would_update:{relative}")
            _record(report, verbose, "would_update", relative, "simulation dry-run")
            continue

        try:
            _copy_file(src_file, dst_file)
            report.updated.append(relative)
            report.actions.append(f"update:{relative}")
            _record(report, verbose, "update", relative, "fichier remplacé")
        except Exception as exc:  # pragma: no cover - dépendant du système
            report.errors.append(f"{relative}: {exc}")
            _record(report, verbose, "error", relative, str(exc))

    for relative in comparison["identical"]:
        report.identical.append(relative)
        report.actions.append(f"keep:{relative}")
        _record(report, verbose, "keep", relative, "identique")

    report.identical = sorted(set(report.identical))
    report.missing = sorted(set(report.missing))
    report.to_update = sorted(set(report.to_update))
    report.skipped = sorted(set(report.skipped))
    report.errors = sorted(set(report.errors))
    report.actions = sorted(set(report.actions))

    if summary:
        if dry_run:
            print(
                f"Simulation dry-run terminée. À copier: {len(report.missing)}, "
                f"à mettre à jour: {len(report.to_update)}, identiques: {len(report.identical)}, "
                f"ignorés: {len(report.skipped)}"
            )
        else:
            print(
                f"Synchronisation terminée. Copiés: {len(report.copied)}, "
                f"mis à jour: {len(report.updated)}, identiques: {len(report.identical)}, "
                f"ignorés: {len(report.skipped)}"
            )

    return report.as_dict()
