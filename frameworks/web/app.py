from pathlib import Path
from typing import Optional

from flask import Flask

from core.use_cases.repositorio_livros import LivroRepository


def create_app(
    repositorio: Optional[LivroRepository] = None,
    modo_teste: bool = False,
) -> Flask:
    """Composition root: monta todas as dependências e retorna o app Flask.

    Em produção, `repositorio` é None -> usa SQLite default.
    Em testes, passa-se um FakeLivroRepositorio.
    """
    if repositorio is None:
        from frameworks.db.sqlite_conn import abrir_conexao
        from adapters.repositorios.livro_repositorio_sqlite import (
            LivroRepositorioSQLite,
        )
        conn = abrir_conexao()
        repositorio = LivroRepositorioSQLite(conn)

    base_dir = Path(__file__).resolve().parent
    app = Flask(
        __name__,
        template_folder=str(base_dir / "templates"),
        static_folder=str(base_dir / "static"),
    )
    app.config["TESTING"] = modo_teste
    app.secret_key = "labclean-dev-key"  # protótipo educacional

    from frameworks.web.rotas import criar_blueprint
    app.register_blueprint(criar_blueprint(repositorio))

    return app
