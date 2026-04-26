import pytest

from core.entities.livro import LivroInvalido
from core.use_cases.cadastrar_livro import CadastrarLivro
from tests.fakes.fake_livro_repositorio import FakeLivroRepositorio


@pytest.fixture
def repo():
    return FakeLivroRepositorio()


class TestCadastrarLivro:
    def test_cadastra_livro_e_atribui_id(self, repo):
        caso = CadastrarLivro(repo)

        livro = caso.executar(
            titulo="Dom Casmurro",
            autor="Machado de Assis",
            genero="Romance",
            preco=39.90,
            ano=1899,
        )

        assert livro.id == 1
        assert livro.titulo == "Dom Casmurro"
        assert repo.listar() == [livro]

    def test_ids_sao_incrementais(self, repo):
        caso = CadastrarLivro(repo)
        l1 = caso.executar(titulo="A", autor="X", genero="G", preco=1.0, ano=2000)
        l2 = caso.executar(titulo="B", autor="Y", genero="H", preco=2.0, ano=2001)

        assert l1.id == 1
        assert l2.id == 2

    def test_propaga_validacao_da_entity(self, repo):
        caso = CadastrarLivro(repo)
        with pytest.raises(LivroInvalido):
            caso.executar(
                titulo="", autor="X", genero="G", preco=1.0, ano=2000
            )
        assert repo.listar() == []
