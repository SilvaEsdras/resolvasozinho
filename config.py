"""Configuracoes centrais da aplicacao SOS TI."""

from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent


class Config:
    APP_NAME = "SOS TI: Guia Visual de Autoatendimento"
    APP_SUBTITLE = "Resolva os problemas mais comuns seguindo prints reais, passo a passo."
    SUPPORT_TEAM_NAME = os.environ.get("SUPPORT_TEAM_NAME", "Equipe de Suporte de TI")
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-troque-esta-chave-em-producao")
    DEBUG = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    PORT = int(os.environ.get("PORT", "5000"))

    # Diretorios estaticos e de prints
    TEMPLATES_DIR = BASE_DIR / "templates"
    STATIC_DIR = BASE_DIR / "static"
    PRINTS_DIR = STATIC_DIR / "prints"
    PRINTS_BASE_URL = os.environ.get("PRINTS_BASE_URL", "/static/prints").rstrip("/")
    ALLOWED_EXTENSIONS = ("png", "jpg", "jpeg", "webp")

    # Filtro padrao ('all', 'win10' ou 'win11')
    DEFAULT_OS_FILTER = "all"

    # Origens liberadas para incorporacao via iframe no Google Sites
    ALLOWED_FRAME_ANCESTORS = os.environ.get(
        "ALLOWED_FRAME_ANCESTORS",
        "'self' https://sites.google.com https://*.googleusercontent.com https://*.gstatic.com",
    )
