import pytest

from frameworks.web.app import create_app
from tests.fakes.fake_livro_repositorio import FakeLivroRepositorio


@pytest.fixture
def repo():
    return FakeLivroRepositorio()


@pytest.fixture
def client(repo):
    app = create_app(repositorio=repo, modo_teste=True)
    return app.test_client()


class TestRotaListar:
    def test_get_raiz_retorna_200(self, client):
        resp = client.get("/")
        assert resp.status_code == 200

    def test_get_livros_json_lista_vazia(self, client):
        resp = client.get("/api/livros")
        assert resp.status_code == 200
        assert resp.get_json() == {"livros": []}

    def test_get_livros_json_apos_cadastro(self, client, repo):
        from core.entities.livro import Livro
        repo.salvar(Livro(titulo="A", autor="X", genero="G", preco=10.0, ano=2000))

        resp = client.get("/api/livros")
        data = resp.get_json()

        assert resp.status_code == 200
        assert len(data["livros"]) == 1
        assert data["livros"][0]["titulo"] == "A"
        assert data["livros"][0]["preco_brl"] == "R$ 10,00"


class TestRotaCadastrar:
    def test_post_livros_cria_livro(self, client, repo):
        resp = client.post(
            "/livros",
            data={
                "titulo": "Novo",
                "autor": "Autor",
                "genero": "Gênero",
                "preco": "29.90",
                "ano": "2020",
            },
        )

        assert resp.status_code in (200, 302)  # redirect ou partial HTMX
        assert len(repo.listar()) == 1
        assert repo.listar()[0].titulo == "Novo"

    def test_post_livros_invalido_retorna_422(self, client, repo):
        resp = client.post(
            "/livros",
            data={
                "titulo": "",  # inválido
                "autor": "X",
                "genero": "G",
                "preco": "10.0",
                "ano": "2000",
            },
        )

        assert resp.status_code == 422
        assert len(repo.listar()) == 0


class TestRotaAtualizar:
    def test_post_atualizar_livro_existente(self, client, repo):
        from core.entities.livro import Livro
        salvo = repo.salvar(
            Livro(titulo="Antigo", autor="X", genero="G", preco=10.0, ano=2000)
        )

        resp = client.post(
            f"/livros/{salvo.id}/editar",
            data={
                "titulo": "Novo",
                "autor": "Y",
                "genero": "H",
                "preco": "20.0",
                "ano": "2010",
            },
        )

        assert resp.status_code in (200, 302)
        recarregado = repo.obter_por_id(salvo.id)
        assert recarregado.titulo == "Novo"

    def test_post_atualizar_inexistente_retorna_404(self, client):
        resp = client.post(
            "/livros/999/editar",
            data={
                "titulo": "X", "autor": "Y", "genero": "G",
                "preco": "1.0", "ano": "2000",
            },
        )
        assert resp.status_code == 404


class TestRotaDeletar:
    def test_post_deletar_remove(self, client, repo):
        from core.entities.livro import Livro
        salvo = repo.salvar(
            Livro(titulo="A", autor="X", genero="G", preco=1.0, ano=2000)
        )

        resp = client.post(f"/livros/{salvo.id}/deletar")

        assert resp.status_code in (200, 302)
        assert repo.listar() == []

    def test_post_deletar_inexistente_retorna_404(self, client):
        resp = client.post("/livros/999/deletar")
        assert resp.status_code == 404


class TestRotaFiltrar:
    def test_filtro_via_query_params(self, client, repo):
        from core.entities.livro import Livro
        repo.salvar(Livro(titulo="O Hobbit", autor="Tolkien", genero="Fantasia",
                          preco=49.0, ano=1937))
        repo.salvar(Livro(titulo="Dom Casmurro", autor="Machado", genero="Romance",
                          preco=39.0, ano=1899))

        resp = client.get("/api/livros?titulo=hobbit")
        data = resp.get_json()

        assert resp.status_code == 200
        assert len(data["livros"]) == 1
        assert data["livros"][0]["titulo"] == "O Hobbit"
