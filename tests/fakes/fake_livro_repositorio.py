from typing import Dict, List

from core.entities.livro import Livro
from core.use_cases.repositorio_livros import (
    LivroNaoEncontrado,
    LivroRepository,
)


class FakeLivroRepositorio(LivroRepository):
    """Implementação em memória para testes — prova que use cases
    não dependem de SQLite/Flask."""

    def __init__(self) -> None:
        self._livros: Dict[int, Livro] = {}
        self._proximo_id = 1

    def salvar(self, livro: Livro) -> Livro:
        if livro.id is None:
            livro.id = self._proximo_id
            self._proximo_id += 1
        self._livros[livro.id] = livro
        return livro

    def obter_por_id(self, livro_id: int) -> Livro:
        if livro_id not in self._livros:
            raise LivroNaoEncontrado(f"livro com id={livro_id} não encontrado")
        return self._livros[livro_id]

    def listar(self) -> List[Livro]:
        return list(self._livros.values())

    def atualizar(self, livro: Livro) -> Livro:
        if livro.id is None or livro.id not in self._livros:
            raise LivroNaoEncontrado(f"livro com id={livro.id} não encontrado")
        self._livros[livro.id] = livro
        return livro

    def deletar(self, livro_id: int) -> None:
        if livro_id not in self._livros:
            raise LivroNaoEncontrado(f"livro com id={livro_id} não encontrado")
        del self._livros[livro_id]
