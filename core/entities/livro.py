from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


class LivroInvalido(ValueError):
    """Levantada quando dados de Livro violam invariantes do domínio."""


@dataclass
class Livro:
    titulo: str
    autor: str
    genero: str
    preco: float
    ano: int
    id: Optional[int] = None

    def __post_init__(self) -> None:
        if not self.titulo or not self.titulo.strip():
            raise LivroInvalido("título não pode ser vazio")
        if not self.autor or not self.autor.strip():
            raise LivroInvalido("autor não pode ser vazio")
        if not self.genero or not self.genero.strip():
            raise LivroInvalido("gênero não pode ser vazio")
        if self.preco < 0:
            raise LivroInvalido("preço não pode ser negativo")
        ano_atual = datetime.now().year
        if self.ano < 1000 or self.ano > ano_atual:
            raise LivroInvalido(
                f"ano deve estar entre 1000 e {ano_atual}, recebido {self.ano}"
            )
