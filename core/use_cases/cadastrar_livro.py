from core.entities.livro import Livro
from core.use_cases.repositorio_livros import LivroRepository


class CadastrarLivro:
    """Cria um novo Livro e persiste via repository injetado (DIP)."""

    def __init__(self, repo: LivroRepository) -> None:
        self._repo = repo

    def executar(
        self,
        *,
        titulo: str,
        autor: str,
        genero: str,
        preco: float,
        ano: int,
    ) -> Livro:
        livro = Livro(
            titulo=titulo,
            autor=autor,
            genero=genero,
            preco=preco,
            ano=ano,
        )
        return self._repo.salvar(livro)
