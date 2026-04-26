from abc import ABC, abstractmethod
from typing import List

from core.entities.livro import Livro


class LivroNaoEncontrado(LookupError):
    """Levantada quando um livro não existe no repositório."""


class LivroRepository(ABC):
    """Porta para persistência de Livros (DIP).

    Use cases dependem desta abstração; implementações concretas
    (SQLite, fake, etc.) ficam em adapters/ ou tests/.
    """

    @abstractmethod
    def salvar(self, livro: Livro) -> Livro:
        """Persiste o livro. Atribui id se for novo. Retorna o livro persistido."""

    @abstractmethod
    def obter_por_id(self, livro_id: int) -> Livro:
        """Busca por id. Lança LivroNaoEncontrado se não existir."""

    @abstractmethod
    def listar(self) -> List[Livro]:
        """Retorna todos os livros."""

    @abstractmethod
    def atualizar(self, livro: Livro) -> Livro:
        """Atualiza livro existente. Lança LivroNaoEncontrado se id inexistente."""

    @abstractmethod
    def deletar(self, livro_id: int) -> None:
        """Remove livro. Lança LivroNaoEncontrado se id inexistente."""
