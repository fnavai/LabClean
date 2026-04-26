import sqlite3
from pathlib import Path
from typing import Iterable

from core.entities.livro import Livro
from adapters.repositorios.livro_repositorio_sqlite import (
    LivroRepositorioSQLite,
    criar_schema,
)


CAMINHO_PADRAO_DB = Path(__file__).resolve().parent.parent.parent / "labclean.db"


SEED_LIVROS: list[dict] = [
    {"titulo": "Dom Casmurro", "autor": "Machado de Assis",
     "genero": "Romance", "preco": 39.90, "ano": 1899},
    {"titulo": "Memórias Póstumas de Brás Cubas", "autor": "Machado de Assis",
     "genero": "Romance", "preco": 42.50, "ano": 1881},
    {"titulo": "O Hobbit", "autor": "J.R.R. Tolkien",
     "genero": "Fantasia", "preco": 49.90, "ano": 1937},
    {"titulo": "Orgulho e Preconceito", "autor": "Jane Austen",
     "genero": "Romance", "preco": 35.00, "ano": 1813},
    {"titulo": "1984", "autor": "George Orwell",
     "genero": "Distopia", "preco": 44.90, "ano": 1949},
    {"titulo": "Cem Anos de Solidão", "autor": "Gabriel García Márquez",
     "genero": "Realismo Mágico", "preco": 59.90, "ano": 1967},
    {"titulo": "O Senhor dos Anéis", "autor": "J.R.R. Tolkien",
     "genero": "Fantasia", "preco": 89.90, "ano": 1954},
    {"titulo": "A Revolução dos Bichos", "autor": "George Orwell",
     "genero": "Sátira", "preco": 32.00, "ano": 1945},
]


def abrir_conexao(caminho: Path = CAMINHO_PADRAO_DB) -> sqlite3.Connection:
    """Abre conexão SQLite, cria schema, popula seed se vazio."""
    conn = sqlite3.connect(caminho, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    criar_schema(conn)
    _popular_seed_se_vazio(conn)
    return conn


def _popular_seed_se_vazio(conn: sqlite3.Connection) -> None:
    cur = conn.execute("SELECT COUNT(*) AS n FROM livros")
    if cur.fetchone()["n"] > 0:
        return
    repo = LivroRepositorioSQLite(conn)
    for dados in SEED_LIVROS:
        repo.salvar(Livro(**dados))
