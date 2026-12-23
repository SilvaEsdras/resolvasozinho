"""Servicos de resolucao de prints, filtragem de guias e formatacao de chamados."""

from copy import deepcopy
from datetime import datetime
from pathlib import Path
import unicodedata

from config import Config
from data.guides import CATEGORIES, GUIDES, SAFETY_RULES


def normalize_text(value: str) -> str:
    """Remove acentos e normaliza para busca case-insensitive."""
    raw = (value or "").lower()
    return "".join(
        ch for ch in unicodedata.normalize("NFD", raw) if unicodedata.category(ch) != "Mn"
    )


def resolve_print_file(
    scope: str,
    file_stem: str,
    prints_dir: Path | None = None,
    base_url: str | None = None,
    allowed_extensions: tuple[str, ...] | None = None,
) -> dict:
    """Localiza o print real no disco evitando tentativas 404 no navegador."""
    target_dir = prints_dir or Config.PRINTS_DIR
    url_base = (base_url or Config.PRINTS_BASE_URL).rstrip("/")
    exts = allowed_extensions or Config.ALLOWED_EXTENSIONS

    for ext in exts:
        candidate = target_dir / scope / f"{file_stem}.{ext}"
        if candidate.is_file():
            return {
                "exists": True,
                "url": f"{url_base}/{scope}/{file_stem}.{ext}",
                "ext": ext,
                "expectedPath": f"static/prints/{scope}/{file_stem}.{ext}",
            }

    return {
        "exists": False,
        "url": None,
        "ext": None,
        "expectedPath": f"static/prints/{scope}/{file_stem}.png",
    }


def get_guides_with_prints(
    os_filter: str = "all",
    category: str = "all",
    query: str = "",
) -> list[dict]:
    """Retorna guias enriquecidos com status real de cada print e filtros aplicados."""
    norm_q = normalize_text(query.strip())
    result = []

    for guide in GUIDES:
        if category != "all" and guide["category"] != category:
            continue

        item = deepcopy(guide)
        resolved_prints = []
        for p in item["prints"]:
            info = resolve_print_file(p["scope"], p["file"])
            p["key"] = f"{p['scope']}/{p['file']}"
            p["exists"] = info["exists"]
            p["url"] = info["url"]
            p["ext"] = info["ext"]
            p["expectedPath"] = info["expectedPath"]
            resolved_prints.append(p)

        item["prints"] = resolved_prints

        if os_filter in ("win10", "win11"):
            scoped = [p for p in resolved_prints if p["scope"] in ("geral", os_filter)]
            item["visiblePrints"] = scoped if scoped else resolved_prints
        else:
            item["visiblePrints"] = resolved_prints

        if norm_q:
            haystack_parts = [
                item["title"],
                item["summary"],
                item["validation"],
                *item["steps"],
                *item.get("shortcuts", []),
                *[f"{p['file']} {p['label']} {p['captureGuide']}" for p in resolved_prints],
            ]
            if norm_q not in normalize_text(" ".join(haystack_parts)):
                continue

        result.append(item)

    return result


def get_prints_status_summary() -> dict:
    """Escaneia todos os 34 prints mapeados e devolve status e contagens reais."""
    items = []
    counts = {
        "all": {"total": 0, "loaded": 0, "pending": 0},
        "win10": {"total": 0, "loaded": 0, "pending": 0},
        "win11": {"total": 0, "loaded": 0, "pending": 0},
        "geral": {"total": 0, "loaded": 0, "pending": 0},
    }

    for guide in GUIDES:
        for p in guide["prints"]:
            info = resolve_print_file(p["scope"], p["file"])
            scope = p["scope"]
            counts["all"]["total"] += 1
            counts[scope]["total"] += 1
            if info["exists"]:
                counts["all"]["loaded"] += 1
                counts[scope]["loaded"] += 1
            else:
                counts["all"]["pending"] += 1
                counts[scope]["pending"] += 1

            items.append(
                {
                    "guideId": guide["id"],
                    "guideTitle": guide["title"],
                    "category": guide["category"],
                    "scope": scope,
                    "file": p["file"],
                    "label": p["label"],
                    "captureGuide": p["captureGuide"],
                    "key": f"{scope}/{p['file']}",
                    "exists": info["exists"],
                    "url": info["url"],
                    "expectedPath": info["expectedPath"],
                }
            )

    return {"counts": counts, "items": items}


def build_bootstrap_payload() -> dict:
    """Monta o payload inicial embutido no HTML para carregamento instantaneo."""
    return {
        "config": {
            "appName": Config.APP_NAME,
            "appSubtitle": Config.APP_SUBTITLE,
            "supportTeamName": Config.SUPPORT_TEAM_NAME,
            "printsBaseUrl": Config.PRINTS_BASE_URL,
            "defaultOsFilter": Config.DEFAULT_OS_FILTER,
        },
        "categories": CATEGORIES,
        "safetyRules": SAFETY_RULES,
        "guides": get_guides_with_prints(),
        "printsSummary": get_prints_status_summary(),
    }


def format_ticket_text(payload: dict) -> dict:
    """Gera o texto padronizado de chamado pronto para colar no Service Desk."""
    guide_id = int(payload.get("guideId", 1))
    guide = next((g for g in GUIDES if g["id"] == guide_id), GUIDES[0])

    checked_indices = set()
    for raw_idx in payload.get("checkedSteps", []):
        try:
            checked_indices.add(int(raw_idx))
        except (TypeError, ValueError):
            continue

    user = (payload.get("user") or "").strip() or "(não informado)"
    sector = (payload.get("sector") or "").strip() or "(não informado)"
    asset = (payload.get("asset") or "").strip() or "(não informado)"
    os_name = (payload.get("os") or "").strip() or "Não sei informar"
    extra = (payload.get("extra") or "").strip() or "Nenhum detalhe adicional."

    now = datetime.now()
    protocol = f"SOS-{now.strftime('%Y%m%d-%H%M%S')}"
    steps_lines = [
        f"[{'x' if idx in checked_indices else ' '}] {step}"
        for idx, step in enumerate(guide["steps"])
    ]

    text = "\n".join(
        [
            f"CHAMADO DE SUPORTE - {Config.APP_NAME}",
            f"Referência: {protocol} | Data: {now.strftime('%d/%m/%Y %H:%M')}",
            f"Problema: #{guide['id']:02d} - {guide['title']}",
            f"Sistema: {os_name}",
            f"Solicitante: {user}",
            f"Setor / Ramal: {sector}",
            f"Patrimônio / Nome do PC: {asset}",
            "",
            "Verificações já tentadas pelo usuário:",
            *steps_lines,
            "",
            f"Observações adicionais: {extra}",
        ]
    )

    return {"protocol": protocol, "text": text}
