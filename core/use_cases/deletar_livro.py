from core.use_cases.repositorio_livros import LivroRepository


class DeletarLivro:
    def __init__(self, repo: LivroRepository) -> None:
        self._repo = repo

    def executar(self, livro_id: int) -> None:
        self._repo.deletar(livro_id)
