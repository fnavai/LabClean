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


from core.use_cases.listar_livros import ListarLivros
from core.use_cases.obter_livro import ObterLivro
from core.use_cases.repositorio_livros import LivroNaoEncontrado


class TestListarLivros:
    def test_retorna_vazio_quando_nao_ha_livros(self, repo):
        caso = ListarLivros(repo)
        assert caso.executar() == []

    def test_retorna_todos_os_livros(self, repo):
        cadastrar = CadastrarLivro(repo)
        cadastrar.executar(titulo="A", autor="X", genero="G", preco=1.0, ano=2000)
        cadastrar.executar(titulo="B", autor="Y", genero="H", preco=2.0, ano=2001)

        caso = ListarLivros(repo)
        livros = caso.executar()

        assert len(livros) == 2
        assert {l.titulo for l in livros} == {"A", "B"}


class TestObterLivro:
    def test_obtem_livro_existente(self, repo):
        cadastrar = CadastrarLivro(repo)
        criado = cadastrar.executar(
            titulo="A", autor="X", genero="G", preco=1.0, ano=2000
        )

        caso = ObterLivro(repo)
        encontrado = caso.executar(criado.id)

        assert encontrado.id == criado.id
        assert encontrado.titulo == "A"

    def test_lanca_quando_id_nao_existe(self, repo):
        caso = ObterLivro(repo)
        with pytest.raises(LivroNaoEncontrado):
            caso.executar(999)


from core.use_cases.atualizar_livro import AtualizarLivro


class TestAtualizarLivro:
    def test_atualiza_campos_de_livro_existente(self, repo):
        cadastrar = CadastrarLivro(repo)
        criado = cadastrar.executar(
            titulo="Antigo", autor="X", genero="G", preco=10.0, ano=2000
        )

        caso = AtualizarLivro(repo)
        atualizado = caso.executar(
            livro_id=criado.id,
            titulo="Novo Título",
            autor="Y",
            genero="H",
            preco=20.0,
            ano=2010,
        )

        assert atualizado.id == criado.id
        assert atualizado.titulo == "Novo Título"
        assert atualizado.autor == "Y"
        assert atualizado.preco == 20.0

        recarregado = ObterLivro(repo).executar(criado.id)
        assert recarregado.titulo == "Novo Título"

    def test_lanca_se_livro_nao_existe(self, repo):
        caso = AtualizarLivro(repo)
        with pytest.raises(LivroNaoEncontrado):
            caso.executar(
                livro_id=999, titulo="X", autor="Y", genero="G",
                preco=1.0, ano=2000,
            )

    def test_propaga_validacao_da_entity(self, repo):
        cadastrar = CadastrarLivro(repo)
        criado = cadastrar.executar(
            titulo="A", autor="X", genero="G", preco=1.0, ano=2000
        )

        caso = AtualizarLivro(repo)
        with pytest.raises(LivroInvalido):
            caso.executar(
                livro_id=criado.id, titulo="A", autor="X",
                genero="G", preco=-5.0, ano=2000,
            )


from core.use_cases.deletar_livro import DeletarLivro


class TestDeletarLivro:
    def test_deleta_livro_existente(self, repo):
        cadastrar = CadastrarLivro(repo)
        criado = cadastrar.executar(
            titulo="A", autor="X", genero="G", preco=1.0, ano=2000
        )

        caso = DeletarLivro(repo)
        caso.executar(criado.id)

        assert repo.listar() == []

    def test_lanca_se_livro_nao_existe(self, repo):
        caso = DeletarLivro(repo)
        with pytest.raises(LivroNaoEncontrado):
            caso.executar(999)
