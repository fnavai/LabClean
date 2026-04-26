from typing import List

from core.entities.livro import Livro
from core.use_cases.repositorio_livros import LivroRepository


class ListarLivros:
    def __init__(self, repo: LivroRepository) -> None:
        self._repo = repo

    def executar(self) -> List[Livro]:
        return self._repo.listar()
