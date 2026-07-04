from __future__ import annotations

import argparse
import json
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from quality.creative_linter import run_creative_linter
from renderer import render_video
from sync.timeline_builder import build_timeline
from tts import TTSManager
from utils import AivecError, ROOT, ensure_directories
from validator import has_errors, validate_project


def _log(command: str, status: str, details: dict[str, Any]) -> None:
    path = ROOT / "project/output/logs/last_run.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "command": command,
        "status": status,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        **details,
    }
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def command_validate() -> int:
    issues = validate_project(ROOT)
    if not issues:
        print("OK — projeto tecnicamente válido.")
        _log("validate", "ok", {"issues": 0})
        return 0
    for issue in issues:
        print(issue.format())
    errors = sum(issue.severity == "error" for issue in issues)
    warnings = len(issues) - errors
    print(f"Validação concluída: {errors} erro(s), {warnings} aviso(s).")
    _log("validate", "error" if errors else "ok", {"errors": errors, "warnings": warnings})
    return 1 if errors else 0


def command_tts() -> int:
    generated = TTSManager(ROOT).generate()
    print(f"OK — {len(generated)} arquivo(s) de narração gerado(s).")
    for path in generated:
        print(f"  {path.relative_to(ROOT)}")
    _log("tts", "ok", {"generated": len(generated)})
    return 0


def command_sync() -> int:
    timeline, master = build_timeline(ROOT)
    print(f"OK — timeline criada com {len(timeline)} legenda(s).")
    print("  project/subtitles/captions_timeline.json")
    print("  project/subtitles/final.srt")
    print("  project/subtitles/final.ass")
    if master:
        print(f"  {master.relative_to(ROOT)}")
    _log("sync", "ok", {"captions": len(timeline), "master_audio": str(master or "")})
    return 0


def _validated_render(preview: bool) -> int:
    issues = validate_project(ROOT)
    errors = [issue for issue in issues if issue.severity == "error"]
    if errors:
        for issue in errors:
            print(issue.format())
        raise AivecError("Renderização cancelada: corrija os erros técnicos acima.")
    output = render_video(ROOT, preview=preview)
    label = "Preview" if preview else "Vídeo final"
    print(f"OK — {label} gerado em {output.relative_to(ROOT)}")
    _log("preview" if preview else "render", "ok", {"output": str(output)})
    return 0


def command_quality() -> int:
    warnings = run_creative_linter(ROOT)
    if not warnings:
        print("OK — nenhum alerta criativo detectado pelas regras atuais.")
    else:
        for warning in warnings:
            print(warning.format())
        print(f"Quality-check concluído com {len(warnings)} aviso(s) não bloqueante(s).")
    _log("quality-check", "ok", {"warnings": len(warnings)})
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ai_video_editor_core",
        description="Editor de vídeo local dirigido por JSON.",
    )
    parser.add_argument(
        "command",
        choices=("validate", "tts", "sync", "preview", "render", "quality-check"),
        help="Operação a executar.",
    )
    parser.add_argument("--debug", action="store_true", help="Exibir traceback em caso de falha.")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    ensure_directories(ROOT)
    commands = {
        "validate": command_validate,
        "tts": command_tts,
        "sync": command_sync,
        "preview": lambda: _validated_render(True),
        "render": lambda: _validated_render(False),
        "quality-check": command_quality,
    }
    try:
        return commands[args.command]()
    except (AivecError, ValueError, OSError) as exc:
        print(f"ERRO — {exc}", file=sys.stderr)
        _log(args.command, "error", {"message": str(exc)})
        if args.debug:
            traceback.print_exc()
        return 1
    except Exception as exc:  # proteção de CLI; --debug preserva diagnóstico detalhado
        print(f"ERRO inesperado — {exc}", file=sys.stderr)
        _log(args.command, "error", {"message": str(exc), "type": type(exc).__name__})
        if args.debug:
            traceback.print_exc()
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

