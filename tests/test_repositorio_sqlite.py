import sqlite3
import pytest

from core.entities.livro import Livro
from core.use_cases.repositorio_livros import LivroNaoEncontrado
from adapters.repositorios.livro_repositorio_sqlite import (
    LivroRepositorioSQLite,
    criar_schema,
)


@pytest.fixture
def conn():
    c = sqlite3.connect(":memory:")
    c.row_factory = sqlite3.Row
    criar_schema(c)
    yield c
    c.close()


@pytest.fixture
def repo(conn):
    return LivroRepositorioSQLite(conn)


class TestLivroRepositorioSQLite:
    def test_salvar_atribui_id_para_novo_livro(self, repo):
        livro = Livro(
            titulo="Dom Casmurro", autor="Machado de Assis",
            genero="Romance", preco=39.90, ano=1899,
        )

        salvo = repo.salvar(livro)

        assert salvo.id is not None
        assert salvo.id > 0

    def test_obter_por_id_recupera_dados_corretos(self, repo):
        livro = Livro(
            titulo="Dom Casmurro", autor="Machado de Assis",
            genero="Romance", preco=39.90, ano=1899,
        )
        salvo = repo.salvar(livro)

        recuperado = repo.obter_por_id(salvo.id)

        assert recuperado.id == salvo.id
        assert recuperado.titulo == "Dom Casmurro"
        assert recuperado.autor == "Machado de Assis"
        assert recuperado.preco == 39.90
        assert recuperado.ano == 1899

    def test_obter_por_id_lanca_se_nao_existe(self, repo):
        with pytest.raises(LivroNaoEncontrado):
            repo.obter_por_id(999)

    def test_listar_retorna_todos_em_ordem_de_id(self, repo):
        repo.salvar(Livro(titulo="A", autor="X", genero="G", preco=1.0, ano=2000))
        repo.salvar(Livro(titulo="B", autor="Y", genero="H", preco=2.0, ano=2001))

        livros = repo.listar()

        assert len(livros) == 2
        assert [l.titulo for l in livros] == ["A", "B"]

    def test_atualizar_persiste_alteracoes(self, repo):
        salvo = repo.salvar(
            Livro(titulo="Antigo", autor="X", genero="G", preco=10.0, ano=2000)
        )
        novo = Livro(
            id=salvo.id, titulo="Novo", autor="Y",
            genero="H", preco=20.0, ano=2010,
        )

        repo.atualizar(novo)

        recarregado = repo.obter_por_id(salvo.id)
        assert recarregado.titulo == "Novo"
        assert recarregado.preco == 20.0

    def test_atualizar_lanca_se_nao_existe(self, repo):
        livro = Livro(
            id=999, titulo="X", autor="Y", genero="G", preco=1.0, ano=2000
        )
        with pytest.raises(LivroNaoEncontrado):
            repo.atualizar(livro)

    def test_deletar_remove_livro(self, repo):
        salvo = repo.salvar(
            Livro(titulo="A", autor="X", genero="G", preco=1.0, ano=2000)
        )

        repo.deletar(salvo.id)

        assert repo.listar() == []

    def test_deletar_lanca_se_nao_existe(self, repo):
        with pytest.raises(LivroNaoEncontrado):
            repo.deletar(999)
