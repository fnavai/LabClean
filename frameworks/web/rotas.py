from flask import Blueprint, jsonify, redirect, render_template, request, url_for

from adapters.controllers.livro_controller import LivroController
from core.use_cases.repositorio_livros import LivroRepository


def criar_blueprint(repo: LivroRepository) -> Blueprint:
    bp = Blueprint(
        "livros", __name__,
        template_folder="templates",
        static_folder="static",
    )
    ctrl = LivroController(repo)

    def _is_htmx() -> bool:
        return request.headers.get("HX-Request") == "true"

    @bp.get("/")
    def index():
        ctx = ctrl.listar_view(request)
        return render_template("lista.html", **ctx)

    @bp.get("/api/livros")
    def listar_json():
        body, status = ctrl.listar_json(request)
        return jsonify(body), status

    @bp.get("/livros/novo")
    def form_novo():
        return render_template("form.html", livro=None, erro=None)

    @bp.post("/livros")
    def criar():
        body, status = ctrl.cadastrar(request)
        if status == 200:
            if _is_htmx():
                # devolve grid atualizado
                ctx = ctrl.listar_view(request)
                resp = render_template("partials/grid_livros.html", **ctx)
                return resp, 200, {"HX-Trigger": "livro-criado"}
            return redirect(url_for("livros.index"))
        # 422
        return render_template("form.html", livro=None, erro=body["erro"]), 422

    @bp.get("/livros/<int:livro_id>/editar")
    def form_editar(livro_id: int):
        body, status = ctrl.obter_para_form(livro_id)
        if status == 404:
            return render_template("404.html"), 404
        return render_template("form.html", livro=body["livro"], erro=None)

    @bp.post("/livros/<int:livro_id>/editar")
    def atualizar(livro_id: int):
        body, status = ctrl.atualizar(request, livro_id)
        if status == 200:
            if _is_htmx():
                ctx = ctrl.listar_view(request)
                return render_template("partials/grid_livros.html", **ctx), 200, \
                       {"HX-Trigger": "livro-atualizado"}
            return redirect(url_for("livros.index"))
        if status == 404:
            return render_template("404.html"), 404
        # 422
        body_form, _ = ctrl.obter_para_form(livro_id)
        return render_template(
            "form.html", livro=body_form.get("livro"), erro=body["erro"]
        ), 422

    @bp.post("/livros/<int:livro_id>/deletar")
    def deletar(livro_id: int):
        body, status = ctrl.deletar(livro_id)
        if status == 404:
            return render_template("404.html"), 404
        if _is_htmx():
            ctx = ctrl.listar_view(request)
            return render_template("partials/grid_livros.html", **ctx), 200, \
                   {"HX-Trigger": "livro-deletado"}
        return redirect(url_for("livros.index"))

    return bp
