from typing import List, Optional

from core.entities.livro import Livro
from core.use_cases.repositorio_livros import LivroRepository


class FiltrarLivros:
    def __init__(self, repo: LivroRepository) -> None:
        self._repo = repo

    def executar(
        self,
        *,
        titulo: Optional[str] = None,
        autor: Optional[str] = None,
        genero: Optional[str] = None,
    ) -> List[Livro]:
        livros = self._repo.listar()

        if titulo and titulo.strip():
            t = titulo.strip().lower()
            livros = [l for l in livros if t in l.titulo.lower()]
        if autor and autor.strip():
            a = autor.strip().lower()
            livros = [l for l in livros if a in l.autor.lower()]
        if genero and genero.strip():
            g = genero.strip().lower()
            livros = [l for l in livros if g in l.genero.lower()]

        return livros
