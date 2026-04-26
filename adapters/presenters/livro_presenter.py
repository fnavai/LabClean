from typing import List

from core.entities.livro import Livro

# Paleta de cores para capas — derivada do hash do título (consistente).
_PALETA_CORES = [
    "bg-rose-500",
    "bg-amber-500",
    "bg-emerald-500",
    "bg-sky-500",
    "bg-indigo-500",
    "bg-fuchsia-500",
    "bg-teal-500",
    "bg-orange-500",
]


class LivroPresenter:
    """Converte entidades Livro para dicts prontos para view (Jinja)."""

    @staticmethod
    def para_view(livro: Livro) -> dict:
        return {
            "id": livro.id,
            "titulo": livro.titulo,
            "autor": livro.autor,
            "genero": livro.genero,
            "ano": livro.ano,
            "preco": livro.preco,
            "preco_brl": LivroPresenter._formatar_brl(livro.preco),
            "inicial": livro.titulo.strip()[0].upper(),
            "cor_capa": LivroPresenter._cor_capa(livro.titulo),
        }

    @staticmethod
    def para_lista(livros: List[Livro]) -> List[dict]:
        return [LivroPresenter.para_view(l) for l in livros]

    @staticmethod
    def _formatar_brl(valor: float) -> str:
        # "R$ 39,90" — sem depender de locale (varia por OS).
        inteiro, _, frac = f"{valor:.2f}".partition(".")
        return f"R$ {inteiro},{frac}"

    @staticmethod
    def _cor_capa(titulo: str) -> str:
        idx = sum(ord(c) for c in titulo) % len(_PALETA_CORES)
        return _PALETA_CORES[idx]
