from __future__ import annotations

import argparse
from pathlib import Path

from sync_on_you.sync import compare_directories, sync_directories


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Synchronise deux répertoires avec comparaison de contenu.")
    parser.add_argument("--source", required=True, help="Répertoire source")
    parser.add_argument("--destination", required=True, help="Répertoire destination")
    parser.add_argument("--interactive", action="store_true", help="Demande une confirmation avant de remplacer ou copier un fichier")
    parser.add_argument("--force", action="store_true", help="Force la mise à jour sans confirmation")
    parser.add_argument("--dry-run", action="store_true", help="Simule les actions sans modifier la destination")
    parser.add_argument("--report", help="Chemin du rapport (TXT ou HTML). Si absent, affiche le résumé dans la console.")
    parser.add_argument("--no-summary", action="store_true", help="N'affiche pas le résumé final dans la console")
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Affiche chaque fichier traité (copié, mis à jour, ignoré, identique, erreur) au fur et à mesure",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Refuse les fichiers dont le checksum ou les dates ne permettent pas de conclure "
        "(termine avec un code de sortie non nul si des erreurs sont rencontrées)",
    )
    return parser


def _render_html_report(report: dict) -> str:
    html = "<html><body><h1>Rapport de synchronisation</h1>"
    for key in ["missing", "to_update", "identical", "copied", "updated", "skipped", "errors"]:
        html += f"<h2>{key}</h2><ul>"
        for item in report.get(key, []):
            html += f"<li>{item}</li>"
        html += "</ul>"
    html += "</body></html>"
    return html


def _render_text_report(report: dict) -> str:
    body = [
        "Rapport de synchronisation",
        "========================",
        "",
        f"Fichiers manquants: {len(report.get('missing', []))}",
        f"Fichiers à mettre à jour: {len(report.get('to_update', []))}",
        f"Fichiers identiques: {len(report.get('identical', []))}",
        f"Fichiers copiés: {len(report.get('copied', []))}",
        f"Fichiers mis à jour: {len(report.get('updated', []))}",
        f"Fichiers ignorés: {len(report.get('skipped', []))}",
        "",
        "missing:", *[f"- {item}" for item in report.get("missing", [])],
        "",
        "to_update:", *[f"- {item}" for item in report.get("to_update", [])],
        "",
        "copied:", *[f"- {item}" for item in report.get("copied", [])],
        "",
        "updated:", *[f"- {item}" for item in report.get("updated", [])],
        "",
        "skipped:", *[f"- {item}" for item in report.get("skipped", [])],
        "",
        "errors:", *[f"- {item}" for item in report.get("errors", [])],
        "",
        "decisions:",
    ]
    for decision in report.get("decisions", []):
        body.append(f"- {decision['action']}: {decision['relative_path']} ({decision['reason']})")

    return "\n".join(body) + "\n"


def _write_report(path: str | Path, report: dict) -> None:
    report_path = Path(path)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    if report_path.suffix.lower() == ".html":
        report_path.write_text(_render_html_report(report), encoding="utf-8")
    else:
        report_path.write_text(_render_text_report(report), encoding="utf-8")


def main() -> int:
    parser = _build_parser()
    args = parser.parse_args()

    source = Path(args.source)
    destination = Path(args.destination)

    comparison = compare_directories(source, destination)
    if args.report:
        _write_report(args.report, comparison)

    result = sync_directories(
        source,
        destination,
        interactive=args.interactive,
        force=args.force,
        summary=not args.no_summary,
        dry_run=args.dry_run,
        verbose=args.verbose,
    )

    if args.report:
        _write_report(args.report, result)

    if args.strict and result.get("errors"):
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
