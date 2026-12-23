"""Aplicacao principal Flask do SOS TI: Guia Visual de Autoatendimento."""

from flask import Flask, jsonify, render_template, request

from config import Config
from data.guides import CATEGORIES, SAFETY_RULES
from services.catalog import (
    build_bootstrap_payload,
    format_ticket_text,
    get_guides_with_prints,
    get_prints_status_summary,
)


def create_app() -> Flask:
    application = Flask(
        __name__,
        template_folder=str(Config.TEMPLATES_DIR),
        static_folder=str(Config.STATIC_DIR),
    )
    application.config.from_object(Config)

    @application.after_request
    def apply_security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Content-Security-Policy"] = (
            f"frame-ancestors {Config.ALLOWED_FRAME_ANCESTORS};"
        )
        return response

    @application.route("/")
    def index():
        bootstrap = build_bootstrap_payload()
        return render_template(
            "index.html",
            app_name=Config.APP_NAME,
            app_subtitle=Config.APP_SUBTITLE,
            total_prints=bootstrap["printsSummary"]["counts"]["all"]["total"],
            bootstrap_data=bootstrap,
        )

    @application.route("/api/guides")
    def api_guides():
        os_filter = request.args.get("os", "all").lower()
        if os_filter not in ("all", "win10", "win11"):
            os_filter = "all"
        category = request.args.get("category", "all").lower()
        query = request.args.get("q", "")

        guides = get_guides_with_prints(
            os_filter=os_filter,
            category=category,
            query=query,
        )
        return jsonify(
            {
                "os": os_filter,
                "category": category,
                "query": query,
                "count": len(guides),
                "categories": CATEGORIES,
                "safetyRules": SAFETY_RULES,
                "guides": guides,
            }
        )

    @application.route("/api/prints/status")
    def api_prints_status():
        return jsonify(get_prints_status_summary())

    @application.route("/api/tickets/preview", methods=["POST"])
    def api_ticket_preview():
        payload = request.get_json(silent=True) or {}
        try:
            result = format_ticket_text(payload)
        except (TypeError, ValueError):
            return jsonify({"error": "Dados inválidos para gerar o chamado."}), 400
        return jsonify(result)

    @application.route("/health")
    def health():
        summary = get_prints_status_summary()["counts"]["all"]
        return jsonify(
            {
                "status": "ok",
                "app": Config.APP_NAME,
                "guides": len(get_guides_with_prints()),
                "prints_total": summary["total"],
                "prints_loaded": summary["loaded"],
            }
        )

    return application


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=Config.PORT, debug=Config.DEBUG)
