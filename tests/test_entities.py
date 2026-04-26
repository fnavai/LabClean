import pytest
from core.entities.livro import Livro, LivroInvalido


class TestLivroValido:
    def test_constroi_livro_com_dados_validos(self):
        livro = Livro(
            titulo="Dom Casmurro",
            autor="Machado de Assis",
            genero="Romance",
            preco=39.90,
            ano=1899,
        )
        assert livro.titulo == "Dom Casmurro"
        assert livro.autor == "Machado de Assis"
        assert livro.genero == "Romance"
        assert livro.preco == 39.90
        assert livro.ano == 1899
        assert livro.id is None

    def test_aceita_id_explicito(self):
        livro = Livro(
            id=42,
            titulo="X",
            autor="Y",
            genero="Z",
            preco=10.0,
            ano=2000,
        )
        assert livro.id == 42

    def test_aceita_preco_zero(self):
        livro = Livro(
            titulo="X", autor="Y", genero="Z", preco=0.0, ano=2000
        )
        assert livro.preco == 0.0


class TestLivroInvalido:
    def test_rejeita_titulo_vazio(self):
        with pytest.raises(LivroInvalido, match="título"):
            Livro(titulo="", autor="Y", genero="Z", preco=1.0, ano=2000)

    def test_rejeita_titulo_so_espacos(self):
        with pytest.raises(LivroInvalido, match="título"):
            Livro(titulo="   ", autor="Y", genero="Z", preco=1.0, ano=2000)

    def test_rejeita_autor_vazio(self):
        with pytest.raises(LivroInvalido, match="autor"):
            Livro(titulo="X", autor="", genero="Z", preco=1.0, ano=2000)

    def test_rejeita_genero_vazio(self):
        with pytest.raises(LivroInvalido, match="g[êe]nero"):
            Livro(titulo="X", autor="Y", genero="", preco=1.0, ano=2000)

    def test_rejeita_preco_negativo(self):
        with pytest.raises(LivroInvalido, match="pre"):
            Livro(titulo="X", autor="Y", genero="Z", preco=-1.0, ano=2000)

    def test_rejeita_ano_muito_antigo(self):
        with pytest.raises(LivroInvalido, match="ano"):
            Livro(titulo="X", autor="Y", genero="Z", preco=1.0, ano=999)

    def test_rejeita_ano_no_futuro(self):
        from datetime import datetime
        with pytest.raises(LivroInvalido, match="ano"):
            Livro(
                titulo="X", autor="Y", genero="Z", preco=1.0,
                ano=datetime.now().year + 1,
            )
