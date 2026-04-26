from core.entities.livro import Livro
from core.use_cases.repositorio_livros import LivroRepository


class AtualizarLivro:
    def __init__(self, repo: LivroRepository) -> None:
        self._repo = repo

    def executar(
        self,
        *,
        livro_id: int,
        titulo: str,
        autor: str,
        genero: str,
        preco: float,
        ano: int,
    ) -> Livro:
        # Garante que existe — repo lança LivroNaoEncontrado se não.
        self._repo.obter_por_id(livro_id)

        livro = Livro(
            id=livro_id,
            titulo=titulo,
            autor=autor,
            genero=genero,
            preco=preco,
            ano=ano,
        )
        return self._repo.atualizar(livro)
