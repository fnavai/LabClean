from core.entities.livro import Livro
from adapters.presenters.livro_presenter import LivroPresenter


class TestLivroPresenter:
    def test_formata_livro_para_view(self):
        livro = Livro(
            id=1, titulo="Dom Casmurro", autor="Machado de Assis",
            genero="Romance", preco=39.90, ano=1899,
        )

        view = LivroPresenter.para_view(livro)

        assert view["id"] == 1
        assert view["titulo"] == "Dom Casmurro"
        assert view["autor"] == "Machado de Assis"
        assert view["genero"] == "Romance"
        assert view["ano"] == 1899
        assert view["preco_brl"] == "R$ 39,90"
        assert view["inicial"] == "D"
        assert "cor_capa" in view  # CSS class para fundo da capa

    def test_inicial_em_maiuscula(self):
        livro = Livro(
            titulo="o hobbit", autor="X", genero="G", preco=1.0, ano=1937,
        )
        view = LivroPresenter.para_view(livro)
        assert view["inicial"] == "O"

    def test_formata_lista(self):
        l1 = Livro(titulo="A", autor="X", genero="G", preco=1.0, ano=2000)
        l2 = Livro(titulo="B", autor="Y", genero="H", preco=2.5, ano=2001)

        views = LivroPresenter.para_lista([l1, l2])

        assert len(views) == 2
        assert views[0]["titulo"] == "A"
        assert views[1]["preco_brl"] == "R$ 2,50"

    def test_cor_capa_e_consistente_para_mesmo_titulo(self):
        l1 = Livro(titulo="Dom Casmurro", autor="X", genero="G", preco=1.0, ano=1899)
        l2 = Livro(titulo="Dom Casmurro", autor="X", genero="G", preco=1.0, ano=1899)

        v1 = LivroPresenter.para_view(l1)
        v2 = LivroPresenter.para_view(l2)

        assert v1["cor_capa"] == v2["cor_capa"]
