from core.entities.livro import Livro
from core.use_cases.repositorio_livros import LivroRepository


class ObterLivro:
    def __init__(self, repo: LivroRepository) -> None:
        self._repo = repo

    def executar(self, livro_id: int) -> Livro:
        return self._repo.obter_por_id(livro_id)
