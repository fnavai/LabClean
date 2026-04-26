import sqlite3
from typing import List

from core.entities.livro import Livro
from core.use_cases.repositorio_livros import (
    LivroNaoEncontrado,
    LivroRepository,
)


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS livros (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo TEXT NOT NULL,
    autor TEXT NOT NULL,
    genero TEXT NOT NULL,
    preco REAL NOT NULL,
    ano INTEGER NOT NULL
);
"""


def criar_schema(conn: sqlite3.Connection) -> None:
    """Cria a tabela `livros` se não existir."""
    conn.execute(SCHEMA_SQL)
    conn.commit()


class LivroRepositorioSQLite(LivroRepository):
    """Implementa LivroRepository usando sqlite3 (stdlib).

    Mapeia entidades para linhas da tabela `livros`. Não conhece
    Flask, nem nada acima — só o domínio (Livro) e a porta.
    """

    def __init__(self, conn: sqlite3.Connection) -> None:
        if conn.row_factory is not sqlite3.Row:
            conn.row_factory = sqlite3.Row
        self._conn = conn

    def salvar(self, livro: Livro) -> Livro:
        if livro.id is None:
            cur = self._conn.execute(
                "INSERT INTO livros (titulo, autor, genero, preco, ano) "
                "VALUES (?, ?, ?, ?, ?)",
                (livro.titulo, livro.autor, livro.genero, livro.preco, livro.ano),
            )
            self._conn.commit()
            livro.id = cur.lastrowid
        else:
            self._conn.execute(
                "INSERT INTO livros (id, titulo, autor, genero, preco, ano) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (livro.id, livro.titulo, livro.autor, livro.genero,
                 livro.preco, livro.ano),
            )
            self._conn.commit()
        return livro

    def obter_por_id(self, livro_id: int) -> Livro:
        row = self._conn.execute(
            "SELECT id, titulo, autor, genero, preco, ano "
            "FROM livros WHERE id = ?",
            (livro_id,),
        ).fetchone()
        if row is None:
            raise LivroNaoEncontrado(f"livro com id={livro_id} não encontrado")
        return self._row_para_livro(row)

    def listar(self) -> List[Livro]:
        rows = self._conn.execute(
            "SELECT id, titulo, autor, genero, preco, ano FROM livros ORDER BY id"
        ).fetchall()
        return [self._row_para_livro(r) for r in rows]

    def atualizar(self, livro: Livro) -> Livro:
        if livro.id is None:
            raise LivroNaoEncontrado("não é possível atualizar livro sem id")
        cur = self._conn.execute(
            "UPDATE livros SET titulo=?, autor=?, genero=?, preco=?, ano=? "
            "WHERE id=?",
            (livro.titulo, livro.autor, livro.genero, livro.preco,
             livro.ano, livro.id),
        )
        self._conn.commit()
        if cur.rowcount == 0:
            raise LivroNaoEncontrado(f"livro com id={livro.id} não encontrado")
        return livro

    def deletar(self, livro_id: int) -> None:
        cur = self._conn.execute("DELETE FROM livros WHERE id = ?", (livro_id,))
        self._conn.commit()
        if cur.rowcount == 0:
            raise LivroNaoEncontrado(f"livro com id={livro_id} não encontrado")

    @staticmethod
    def _row_para_livro(row: sqlite3.Row) -> Livro:
        return Livro(
            id=row["id"],
            titulo=row["titulo"],
            autor=row["autor"],
            genero=row["genero"],
            preco=float(row["preco"]),
            ano=int(row["ano"]),
        )
