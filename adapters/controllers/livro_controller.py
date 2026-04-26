from typing import Any, Dict, Tuple

from flask import Request

from core.entities.livro import LivroInvalido
from core.use_cases.atualizar_livro import AtualizarLivro
from core.use_cases.cadastrar_livro import CadastrarLivro
from core.use_cases.deletar_livro import DeletarLivro
from core.use_cases.filtrar_livros import FiltrarLivros
from core.use_cases.listar_livros import ListarLivros
from core.use_cases.obter_livro import ObterLivro
from core.use_cases.repositorio_livros import (
    LivroNaoEncontrado,
    LivroRepository,
)
from adapters.presenters.livro_presenter import LivroPresenter


class LivroController:
    """Adapta requests Flask para chamadas dos use cases."""

    def __init__(self, repo: LivroRepository) -> None:
        self._repo = repo
        self._cadastrar = CadastrarLivro(repo)
        self._listar = ListarLivros(repo)
        self._obter = ObterLivro(repo)
        self._atualizar = AtualizarLivro(repo)
        self._deletar = DeletarLivro(repo)
        self._filtrar = FiltrarLivros(repo)

    def listar_view(self, request: Request) -> Dict[str, Any]:
        """Retorna o contexto para a view 'lista.html', já com filtros aplicados."""
        livros = self._filtrar.executar(
            titulo=request.args.get("titulo"),
            autor=request.args.get("autor"),
            genero=request.args.get("genero"),
        )
        return {
            "livros": LivroPresenter.para_lista(livros),
            "filtros": {
                "titulo": request.args.get("titulo", ""),
                "autor": request.args.get("autor", ""),
                "genero": request.args.get("genero", ""),
            },
            "autores": sorted({l.autor for l in self._listar.executar()}),
            "generos": sorted({l.genero for l in self._listar.executar()}),
        }

    def listar_json(self, request: Request) -> Tuple[Dict[str, Any], int]:
        livros = self._filtrar.executar(
            titulo=request.args.get("titulo"),
            autor=request.args.get("autor"),
            genero=request.args.get("genero"),
        )
        return {"livros": LivroPresenter.para_lista(livros)}, 200

    def cadastrar(self, request: Request) -> Tuple[Dict[str, Any], int]:
        try:
            dados = self._extrair_dados(request)
            livro = self._cadastrar.executar(**dados)
        except (LivroInvalido, ValueError) as e:
            return {"erro": str(e)}, 422
        return {"livro": LivroPresenter.para_view(livro)}, 200

    def obter_para_form(
        self, livro_id: int
    ) -> Tuple[Dict[str, Any], int]:
        try:
            livro = self._obter.executar(livro_id)
        except LivroNaoEncontrado as e:
            return {"erro": str(e)}, 404
        return {"livro": LivroPresenter.para_view(livro)}, 200

    def atualizar(
        self, request: Request, livro_id: int
    ) -> Tuple[Dict[str, Any], int]:
        try:
            dados = self._extrair_dados(request)
            livro = self._atualizar.executar(livro_id=livro_id, **dados)
        except LivroNaoEncontrado as e:
            return {"erro": str(e)}, 404
        except (LivroInvalido, ValueError) as e:
            return {"erro": str(e)}, 422
        return {"livro": LivroPresenter.para_view(livro)}, 200

    def deletar(self, livro_id: int) -> Tuple[Dict[str, Any], int]:
        try:
            self._deletar.executar(livro_id)
        except LivroNaoEncontrado as e:
            return {"erro": str(e)}, 404
        return {"id": livro_id}, 200

    @staticmethod
    def _extrair_dados(request: Request) -> Dict[str, Any]:
        form = request.form
        return {
            "titulo": form.get("titulo", "").strip(),
            "autor": form.get("autor", "").strip(),
            "genero": form.get("genero", "").strip(),
            "preco": float(form.get("preco", "0") or 0),
            "ano": int(form.get("ano", "0") or 0),
        }
