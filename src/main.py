from __future__ import annotations

import argparse
import importlib
import sys
import traceback
from pathlib import Path
from typing import Any, Callable

from utils import AivecError, ROOT, ensure_directories, find_executable
from utils.logging_utils import log_command


def _log(command: str, status: str, details: dict[str, Any]) -> None:
    log_command(command, status, details, ROOT)


def command_doctor() -> int:
    checks: list[tuple[str, str, str]] = []
    python_ok = sys.version_info >= (3, 10)
    checks.append(("Python 3.10+", "ok" if python_ok else "error", sys.version.split()[0]))
    for executable, required in (("ffmpeg", True), ("ffprobe", True), ("piper", False), ("espeak-ng", False)):
        found = find_executable(executable)
        checks.append((executable, "ok" if found else ("error" if required else "warning"), found or "não encontrado"))
    for module, label in (("moviepy", "MoviePy"), ("PIL", "Pillow")):
        try:
            imported = importlib.import_module(module)
            detail = str(getattr(imported, "__version__", "instalado"))
            checks.append((label, "ok", detail))
        except ImportError:
            checks.append((label, "error", "não instalado"))
    required_directories = (
        "project/channel", "project/config", "project/input/images", "project/input/videos",
        "project/input/audio/narration", "project/input/audio/music", "project/input/audio/sfx",
        "project/input/text", "project/input/fonts", "project/generated", "project/output/logs",
    )
    missing = [relative for relative in required_directories if not (ROOT / relative).is_dir()]
    checks.append(("Pastas obrigatórias", "error" if missing else "ok", ", ".join(missing) if missing else "estrutura completa"))
    write_test = ROOT / "project/output/logs/.write_test"
    logs_available = write_test.parent.is_dir()
    if logs_available:
        try:
            write_test.write_text("ok", encoding="utf-8")
            write_test.unlink()
            checks.append(("Permissão de escrita", "ok", "project/output/logs"))
        except OSError as exc:
            checks.append(("Permissão de escrita", "error", str(exc)))
    else:
        checks.append(("Permissão de escrita", "error", "project/output/logs não existe"))
    icons = {"ok": "OK", "warning": "AVISO", "error": "ERRO"}
    for name, status, detail in checks:
        print(f"[{icons[status]}] {name}: {detail}")
    errors = sum(status == "error" for _, status, _ in checks)
    warnings = sum(status == "warning" for _, status, _ in checks)
    print(f"Doctor concluído: {errors} erro(s), {warnings} aviso(s) opcional(is).")
    if logs_available:
        _log("doctor", "error" if errors else "ok", {"errors": errors, "warnings": warnings})
    return 1 if errors else 0


def command_ingest() -> int:
    from ingest import build_manifest

    manifest = build_manifest(ROOT)
    count = int(manifest.get("asset_count", 0))
    ignored = len(manifest.get("ignored_files", []))
    print(f"OK — manifest criado com {count} asset(s).")
    print("  project/generated/asset_manifest.json")
    if ignored:
        print(f"AVISO — {ignored} arquivo(s) com formato não suportado foram ignorados.")
    _log("ingest", "ok", {"assets": count, "ignored": ignored})
    return 0


def command_auto_plan() -> int:
    from planning.auto_planner import create_auto_plan

    plan, segments = create_auto_plan(ROOT)
    print(f"OK — rascunho criado com {len(plan.get('scenes', []))} cena(s) e {len(segments)} segmento(s).")
    print("  project/generated/edit_plan.json")
    print("  project/generated/narration_segments.json")
    _log("auto-plan", "ok", {"scenes": len(plan.get("scenes", [])), "segments": len(segments)})
    return 0


def command_validate() -> int:
    from planning.edit_plan_validator import validate_project

    issues = validate_project(ROOT)
    for issue in issues:
        print(issue.format())
    errors = sum(issue.severity == "error" for issue in issues)
    warnings = len(issues) - errors
    if not issues:
        print("OK — projeto tecnicamente válido.")
    print(f"Validação concluída: {errors} erro(s), {warnings} aviso(s).")
    _log("validate", "error" if errors else "ok", {"errors": errors, "warnings": warnings})
    return 1 if errors else 0


def command_tts() -> int:
    from tts import TTSManager

    manager = TTSManager(ROOT)
    generated = manager.generate()
    engine_name = manager.active_engine_name
    print(f"OK — {len(generated)} arquivo(s) de narração gerado(s) com {engine_name}.")
    print("  project/input/audio/narration/generated/")
    if engine_name == "silent":
        print("AVISO — a engine silent gera áudio sem voz; use Windows SAPI, Piper ou eSpeak para narração audível.")
    _log("tts", "ok", {"generated": len(generated), "engine": engine_name})
    return 0


def command_sync() -> int:
    from captions.caption_sync import sync_project

    entries, timeline = sync_project(ROOT)
    print(f"OK — {len(entries)} legenda(s) sincronizada(s); duração {timeline.get('duration', 0):.2f}s.")
    for name in ("captions_timeline.json", "final.srt", "final.ass", "timeline.json"):
        print(f"  project/generated/{name}")
    for warning in timeline.get("warnings", []):
        print(f"AVISO — {warning}")
    _log("sync", "ok", {"captions": len(entries), "warnings": len(timeline.get("warnings", []))})
    return 0


def command_quality() -> int:
    from quality.creative_linter import run_creative_linter

    warnings = run_creative_linter(ROOT)
    if not warnings:
        print("OK — nenhum alerta criativo detectado pelas regras atuais.")
    else:
        for warning in warnings:
            print(warning.format())
        print(f"Quality-check concluído com {len(warnings)} aviso(s) não bloqueante(s).")
    _log("quality-check", "ok", {"warnings": len(warnings)})
    return 0


def _validated_render(preview: bool) -> int:
    from planning.edit_plan_validator import validate_project
    from render.renderer import render_video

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


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="aivec-studio", description="Editor de vídeo local baseado em pastas, manifest e plano compacto.")
    parser.add_argument("command", choices=("doctor", "ingest", "validate", "auto-plan", "tts", "sync", "quality-check", "preview", "render"), help="Operação a executar.")
    parser.add_argument("--debug", action="store_true", help="Exibir traceback em caso de falha.")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if args.command != "doctor":
        ensure_directories(ROOT)
    commands: dict[str, Callable[[], int]] = {
        "doctor": command_doctor, "ingest": command_ingest, "validate": command_validate,
        "auto-plan": command_auto_plan, "tts": command_tts, "sync": command_sync,
        "quality-check": command_quality, "preview": lambda: _validated_render(True),
        "render": lambda: _validated_render(False),
    }
    try:
        return commands[args.command]()
    except (AivecError, ValueError, OSError) as exc:
        print(f"ERRO — {exc}", file=sys.stderr)
        _log(args.command, "error", {"message": str(exc)})
        if args.debug:
            traceback.print_exc()
        return 1
    except Exception as exc:
        print(f"ERRO inesperado — {exc}", file=sys.stderr)
        _log(args.command, "error", {"message": str(exc), "type": type(exc).__name__})
        if args.debug:
            traceback.print_exc()
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
