# LabClean Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Construir um protótipo Flask em Python que demonstre rigorosamente Clean Architecture (núcleo isolado, regra de dependência unidirecional, DIP) com CRUD completo de livros, persistência SQLite e front moderno (Tailwind + HTMX, dark mode).

**Architecture:** Quatro camadas concêntricas: `core/entities` → `core/use_cases` (com interface `LivroRepository`) → `adapters` (controller, repositório SQLite, presenter) → `frameworks` (Flask, Jinja, conexão SQLite). Composition root em `frameworks/web/app.py` injeta o repositório nos use cases via construtor. TDD com pytest, fake repository em memória para testar use cases sem SQLite.

**Tech Stack:** Python 3.11+, Flask, sqlite3 (stdlib), Jinja2, Tailwind CSS via Play CDN, HTMX via CDN, pytest.

**Spec referência:** [`docs/superpowers/specs/2026-04-25-labclean-clean-architecture-design.md`](../specs/2026-04-25-labclean-clean-architecture-design.md)

---

## File Structure

**Criados (nesta ordem aproximada):**

| Arquivo | Responsabilidade |
|---|---|
| `requirements.txt` | Dependências (Flask, pytest) |
| `.gitignore` | Exclui `__pycache__`, `*.db`, `.pytest_cache`, `venv/` |
| `pytest.ini` | Configuração pytest (rootdir, pythonpath) |
| `core/entities/livro.py` | `Livro` dataclass + `LivroInvalido` |
| `core/use_cases/repositorio_livros.py` | ABC `LivroRepository` + `LivroNaoEncontrado` |
| `core/use_cases/cadastrar_livro.py` | Use case Cadastrar |
| `core/use_cases/listar_livros.py` | Use case Listar |
| `core/use_cases/obter_livro.py` | Use case Obter |
| `core/use_cases/atualizar_livro.py` | Use case Atualizar |
| `core/use_cases/deletar_livro.py` | Use case Deletar |
| `core/use_cases/filtrar_livros.py` | Use case Filtrar |
| `tests/fakes/fake_livro_repositorio.py` | Fake in-memory para testes |
| `tests/test_entities.py` | Testes da entity |
| `tests/test_use_cases.py` | Testes dos use cases (com fake) |
| `adapters/presenters/livro_presenter.py` | `Livro → dict` formatado |
| `adapters/repositorios/livro_repositorio_sqlite.py` | Implementação SQLite |
| `tests/test_repositorio_sqlite.py` | Testes do repositório SQLite |
| `adapters/controllers/livro_controller.py` | Controller Flask |
| `tests/test_controllers.py` | Testes de integração com test_client |
| `frameworks/db/sqlite_conn.py` | Conexão, schema, seed |
| `frameworks/web/app.py` | Composition root (`create_app`) |
| `frameworks/web/rotas.py` | Blueprint Flask |
| `frameworks/web/templates/base.html` | Layout base, Tailwind, dark mode, topbar |
| `frameworks/web/templates/lista.html` | Página principal |
| `frameworks/web/templates/form.html` | Criar/editar livro |
| `frameworks/web/templates/partials/card_livro.html` | Card de um livro |
| `frameworks/web/templates/partials/grid_livros.html` | Grid completo (HTMX target) |
| `frameworks/web/templates/partials/modal_confirmar.html` | Modal de confirmar delete |
| `frameworks/web/templates/partials/toast.html` | Toast HTMX |
| `frameworks/web/static/app.js` | Dark mode persistence + toast handler |
| `main.py` | Entry point |
| `README.md` | Documentação |

---

## Task 1: Project scaffolding + git + pytest smoke

**Files:**
- Create: `requirements.txt`, `.gitignore`, `pytest.ini`, `tests/__init__.py`, `tests/test_smoke.py`
- Create: `core/__init__.py`, `core/entities/__init__.py`, `core/use_cases/__init__.py`
- Create: `adapters/__init__.py`, `adapters/controllers/__init__.py`, `adapters/repositorios/__init__.py`, `adapters/presenters/__init__.py`
- Create: `frameworks/__init__.py`, `frameworks/web/__init__.py`, `frameworks/db/__init__.py`
- Create: `tests/fakes/__init__.py`

- [ ] **Step 1: Inicializar git**

```bash
cd /c/Users/felip/Desktop/labclean && git init && git branch -M main
```

Expected: `Initialized empty Git repository in .git/`.

- [ ] **Step 2: Criar .gitignore**

Conteúdo de `.gitignore`:

```
# Python
__pycache__/
*.py[cod]
*$py.class
*.egg-info/
.pytest_cache/
.coverage
htmlcov/

# Virtualenv
venv/
.venv/
env/

# IDE
.vscode/
.idea/
*.swp

# Banco SQLite
*.db
*.sqlite

# OS
.DS_Store
Thumbs.db
```

- [ ] **Step 3: Criar requirements.txt**

```
Flask>=3.0.0
pytest>=8.0.0
```

- [ ] **Step 4: Criar pytest.ini**

```ini
[pytest]
testpaths = tests
python_files = test_*.py
addopts = -v --tb=short
pythonpath = .
```

- [ ] **Step 5: Criar todos os pacotes (`__init__.py` vazios)**

No Git Bash:

```bash
touch core/__init__.py core/entities/__init__.py core/use_cases/__init__.py \
      adapters/__init__.py adapters/controllers/__init__.py adapters/repositorios/__init__.py adapters/presenters/__init__.py \
      frameworks/__init__.py frameworks/web/__init__.py frameworks/db/__init__.py \
      tests/__init__.py tests/fakes/__init__.py
```

Cada arquivo deve ficar vazio (0 bytes). Verificar com `ls -la core/`.

- [ ] **Step 6: Criar `tests/test_smoke.py`**

```python
def test_pytest_funciona():
    assert 1 + 1 == 2
```

- [ ] **Step 7: Instalar deps e rodar pytest**

```bash
pip install -r requirements.txt
pytest
```

Expected: `1 passed`.

- [ ] **Step 8: Commit inicial**

```bash
git add .
git commit -m "chore: scaffold projeto com estrutura clean architecture"
```

---

## Task 2: Entity Livro com validação (TDD)

**Files:**
- Create: `core/entities/livro.py`
- Create: `tests/test_entities.py`

- [ ] **Step 1: Escrever os testes (devem falhar)**

Conteúdo de `tests/test_entities.py`:

```python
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
```

- [ ] **Step 2: Rodar testes — devem falhar**

```bash
pytest tests/test_entities.py
```

Expected: ImportError porque `core.entities.livro` ainda não existe.

- [ ] **Step 3: Implementar entity**

Conteúdo de `core/entities/livro.py`:

```python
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
```

- [ ] **Step 4: Rodar testes — devem passar**

```bash
pytest tests/test_entities.py
```

Expected: 10 passed.

- [ ] **Step 5: Commit**

```bash
git add core/entities/livro.py tests/test_entities.py
git commit -m "feat(core): adicionar entity Livro com invariantes de domínio"
```

---

## Task 3: LivroRepository ABC + FakeLivroRepositorio

**Files:**
- Create: `core/use_cases/repositorio_livros.py`
- Create: `tests/fakes/fake_livro_repositorio.py`

- [ ] **Step 1: Implementar a interface (ABC)**

Conteúdo de `core/use_cases/repositorio_livros.py`:

```python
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
```

- [ ] **Step 2: Implementar fake**

Conteúdo de `tests/fakes/fake_livro_repositorio.py`:

```python
from typing import Dict, List

from core.entities.livro import Livro
from core.use_cases.repositorio_livros import (
    LivroNaoEncontrado,
    LivroRepository,
)


class FakeLivroRepositorio(LivroRepository):
    """Implementação em memória para testes — prova que use cases
    não dependem de SQLite/Flask."""

    def __init__(self) -> None:
        self._livros: Dict[int, Livro] = {}
        self._proximo_id = 1

    def salvar(self, livro: Livro) -> Livro:
        if livro.id is None:
            livro.id = self._proximo_id
            self._proximo_id += 1
        self._livros[livro.id] = livro
        return livro

    def obter_por_id(self, livro_id: int) -> Livro:
        if livro_id not in self._livros:
            raise LivroNaoEncontrado(f"livro com id={livro_id} não encontrado")
        return self._livros[livro_id]

    def listar(self) -> List[Livro]:
        return list(self._livros.values())

    def atualizar(self, livro: Livro) -> Livro:
        if livro.id is None or livro.id not in self._livros:
            raise LivroNaoEncontrado(f"livro com id={livro.id} não encontrado")
        self._livros[livro.id] = livro
        return livro

    def deletar(self, livro_id: int) -> None:
        if livro_id not in self._livros:
            raise LivroNaoEncontrado(f"livro com id={livro_id} não encontrado")
        del self._livros[livro_id]
```

- [ ] **Step 3: Rodar pytest geral (smoke check)**

```bash
pytest
```

Expected: 11 passed (10 entity + 1 smoke). Sem erros de import.

- [ ] **Step 4: Commit**

```bash
git add core/use_cases/repositorio_livros.py tests/fakes/fake_livro_repositorio.py
git commit -m "feat(core): definir LivroRepository (porta) e fake para testes"
```

---

## Task 4: CadastrarLivro use case (TDD)

**Files:**
- Create: `core/use_cases/cadastrar_livro.py`
- Modify: `tests/test_use_cases.py` (criar)

- [ ] **Step 1: Escrever testes**

Conteúdo de `tests/test_use_cases.py`:

```python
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
```

- [ ] **Step 2: Rodar testes — devem falhar**

```bash
pytest tests/test_use_cases.py
```

Expected: ImportError — `cadastrar_livro` não existe.

- [ ] **Step 3: Implementar use case**

Conteúdo de `core/use_cases/cadastrar_livro.py`:

```python
from core.entities.livro import Livro
from core.use_cases.repositorio_livros import LivroRepository


class CadastrarLivro:
    """Cria um novo Livro e persiste via repository injetado (DIP)."""

    def __init__(self, repo: LivroRepository) -> None:
        self._repo = repo

    def executar(
        self,
        *,
        titulo: str,
        autor: str,
        genero: str,
        preco: float,
        ano: int,
    ) -> Livro:
        livro = Livro(
            titulo=titulo,
            autor=autor,
            genero=genero,
            preco=preco,
            ano=ano,
        )
        return self._repo.salvar(livro)
```

- [ ] **Step 4: Rodar testes — devem passar**

```bash
pytest tests/test_use_cases.py
```

Expected: 3 passed.

- [ ] **Step 5: Commit**

```bash
git add core/use_cases/cadastrar_livro.py tests/test_use_cases.py
git commit -m "feat(core): use case CadastrarLivro com TDD"
```

---

## Task 5: ListarLivros + ObterLivro use cases (TDD)

**Files:**
- Create: `core/use_cases/listar_livros.py`
- Create: `core/use_cases/obter_livro.py`
- Modify: `tests/test_use_cases.py` (adicionar classes)

- [ ] **Step 1: Adicionar testes em `tests/test_use_cases.py`**

Anexar ao final do arquivo:

```python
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
```

- [ ] **Step 2: Rodar testes — devem falhar**

```bash
pytest tests/test_use_cases.py
```

Expected: ImportError ou similar.

- [ ] **Step 3: Implementar `ListarLivros`**

Conteúdo de `core/use_cases/listar_livros.py`:

```python
from typing import List

from core.entities.livro import Livro
from core.use_cases.repositorio_livros import LivroRepository


class ListarLivros:
    def __init__(self, repo: LivroRepository) -> None:
        self._repo = repo

    def executar(self) -> List[Livro]:
        return self._repo.listar()
```

- [ ] **Step 4: Implementar `ObterLivro`**

Conteúdo de `core/use_cases/obter_livro.py`:

```python
from core.entities.livro import Livro
from core.use_cases.repositorio_livros import LivroRepository


class ObterLivro:
    def __init__(self, repo: LivroRepository) -> None:
        self._repo = repo

    def executar(self, livro_id: int) -> Livro:
        return self._repo.obter_por_id(livro_id)
```

- [ ] **Step 5: Rodar testes — devem passar**

```bash
pytest tests/test_use_cases.py
```

Expected: 7 passed (3 + 2 + 2).

- [ ] **Step 6: Commit**

```bash
git add core/use_cases/listar_livros.py core/use_cases/obter_livro.py tests/test_use_cases.py
git commit -m "feat(core): use cases ListarLivros e ObterLivro"
```

---

## Task 6: AtualizarLivro use case (TDD)

**Files:**
- Create: `core/use_cases/atualizar_livro.py`
- Modify: `tests/test_use_cases.py`

- [ ] **Step 1: Adicionar testes**

Anexar a `tests/test_use_cases.py`:

```python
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
```

- [ ] **Step 2: Rodar testes — falham**

```bash
pytest tests/test_use_cases.py::TestAtualizarLivro
```

- [ ] **Step 3: Implementar use case**

Conteúdo de `core/use_cases/atualizar_livro.py`:

```python
from core.entities.livro import Livro
from core.use_cases.repositorio_livros import LivroRepository


class AtualizarLivro:
    def __init__(self, repo: LivroRepository) -> None:
        self._repo = repo

    def executar(
        self,
        *,
        livro_id: int,
        titulo: str,
        autor: str,
        genero: str,
        preco: float,
        ano: int,
    ) -> Livro:
        # Garante que existe — repo lança LivroNaoEncontrado se não.
        self._repo.obter_por_id(livro_id)

        livro = Livro(
            id=livro_id,
            titulo=titulo,
            autor=autor,
            genero=genero,
            preco=preco,
            ano=ano,
        )
        return self._repo.atualizar(livro)
```

- [ ] **Step 4: Rodar testes**

```bash
pytest tests/test_use_cases.py::TestAtualizarLivro
```

Expected: 3 passed.

- [ ] **Step 5: Commit**

```bash
git add core/use_cases/atualizar_livro.py tests/test_use_cases.py
git commit -m "feat(core): use case AtualizarLivro"
```

---

## Task 7: DeletarLivro use case (TDD)

**Files:**
- Create: `core/use_cases/deletar_livro.py`
- Modify: `tests/test_use_cases.py`

- [ ] **Step 1: Adicionar testes**

Anexar a `tests/test_use_cases.py`:

```python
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
```

- [ ] **Step 2: Rodar testes — falham**

- [ ] **Step 3: Implementar**

Conteúdo de `core/use_cases/deletar_livro.py`:

```python
from core.use_cases.repositorio_livros import LivroRepository


class DeletarLivro:
    def __init__(self, repo: LivroRepository) -> None:
        self._repo = repo

    def executar(self, livro_id: int) -> None:
        self._repo.deletar(livro_id)
```

- [ ] **Step 4: Rodar testes**

```bash
pytest tests/test_use_cases.py::TestDeletarLivro
```

Expected: 2 passed.

- [ ] **Step 5: Commit**

```bash
git add core/use_cases/deletar_livro.py tests/test_use_cases.py
git commit -m "feat(core): use case DeletarLivro"
```

---

## Task 8: FiltrarLivros use case (TDD)

**Files:**
- Create: `core/use_cases/filtrar_livros.py`
- Modify: `tests/test_use_cases.py`

- [ ] **Step 1: Adicionar testes**

Anexar a `tests/test_use_cases.py`:

```python
from core.use_cases.filtrar_livros import FiltrarLivros


@pytest.fixture
def repo_com_livros(repo):
    cadastrar = CadastrarLivro(repo)
    cadastrar.executar(
        titulo="Dom Casmurro", autor="Machado de Assis",
        genero="Romance", preco=39.90, ano=1899,
    )
    cadastrar.executar(
        titulo="O Hobbit", autor="J.R.R. Tolkien",
        genero="Fantasia", preco=49.90, ano=1937,
    )
    cadastrar.executar(
        titulo="O Senhor dos Anéis", autor="J.R.R. Tolkien",
        genero="Fantasia", preco=89.90, ano=1954,
    )
    return repo


class TestFiltrarLivros:
    def test_sem_criterios_retorna_todos(self, repo_com_livros):
        caso = FiltrarLivros(repo_com_livros)
        livros = caso.executar()
        assert len(livros) == 3

    def test_filtra_por_titulo_partial_case_insensitive(self, repo_com_livros):
        caso = FiltrarLivros(repo_com_livros)
        livros = caso.executar(titulo="hobbit")
        assert len(livros) == 1
        assert livros[0].titulo == "O Hobbit"

    def test_filtra_por_autor(self, repo_com_livros):
        caso = FiltrarLivros(repo_com_livros)
        livros = caso.executar(autor="tolkien")
        assert len(livros) == 2

    def test_filtra_por_genero(self, repo_com_livros):
        caso = FiltrarLivros(repo_com_livros)
        livros = caso.executar(genero="Fantasia")
        assert len(livros) == 2

    def test_combina_filtros_AND(self, repo_com_livros):
        caso = FiltrarLivros(repo_com_livros)
        livros = caso.executar(autor="tolkien", titulo="hobbit")
        assert len(livros) == 1
        assert livros[0].titulo == "O Hobbit"

    def test_filtros_vazios_sao_ignorados(self, repo_com_livros):
        caso = FiltrarLivros(repo_com_livros)
        livros = caso.executar(titulo="", autor="  ", genero=None)
        assert len(livros) == 3

    def test_retorna_vazio_se_nada_corresponde(self, repo_com_livros):
        caso = FiltrarLivros(repo_com_livros)
        livros = caso.executar(titulo="inexistente")
        assert livros == []
```

- [ ] **Step 2: Rodar testes — falham**

- [ ] **Step 3: Implementar**

Conteúdo de `core/use_cases/filtrar_livros.py`:

```python
from typing import List, Optional

from core.entities.livro import Livro
from core.use_cases.repositorio_livros import LivroRepository


class FiltrarLivros:
    def __init__(self, repo: LivroRepository) -> None:
        self._repo = repo

    def executar(
        self,
        *,
        titulo: Optional[str] = None,
        autor: Optional[str] = None,
        genero: Optional[str] = None,
    ) -> List[Livro]:
        livros = self._repo.listar()

        if titulo and titulo.strip():
            t = titulo.strip().lower()
            livros = [l for l in livros if t in l.titulo.lower()]
        if autor and autor.strip():
            a = autor.strip().lower()
            livros = [l for l in livros if a in l.autor.lower()]
        if genero and genero.strip():
            g = genero.strip().lower()
            livros = [l for l in livros if g in l.genero.lower()]

        return livros
```

- [ ] **Step 4: Rodar tudo**

```bash
pytest
```

Expected: 21 passed (10 entity + 1 smoke + 3+2+2+3+2+7 use cases = 21... recalcular: 1 smoke + 10 entity + 3 cadastrar + 2 listar + 2 obter + 3 atualizar + 2 deletar + 7 filtrar = 30 passed).

- [ ] **Step 5: Commit**

```bash
git add core/use_cases/filtrar_livros.py tests/test_use_cases.py
git commit -m "feat(core): use case FiltrarLivros com filtros AND case-insensitive"
```

---

## Task 9: LivroPresenter (TDD)

**Files:**
- Create: `adapters/presenters/livro_presenter.py`
- Create: `tests/test_presenter.py`

- [ ] **Step 1: Escrever testes**

Conteúdo de `tests/test_presenter.py`:

```python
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
```

- [ ] **Step 2: Rodar testes — falham**

- [ ] **Step 3: Implementar presenter**

Conteúdo de `adapters/presenters/livro_presenter.py`:

```python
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
```

- [ ] **Step 4: Rodar testes**

```bash
pytest tests/test_presenter.py
```

Expected: 4 passed.

- [ ] **Step 5: Commit**

```bash
git add adapters/presenters/livro_presenter.py tests/test_presenter.py
git commit -m "feat(adapters): LivroPresenter formata entidades para view"
```

---

## Task 10: LivroRepositorioSQLite (TDD com `:memory:`)

**Files:**
- Create: `adapters/repositorios/livro_repositorio_sqlite.py`
- Create: `tests/test_repositorio_sqlite.py`

- [ ] **Step 1: Escrever testes**

Conteúdo de `tests/test_repositorio_sqlite.py`:

```python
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
```

- [ ] **Step 2: Rodar testes — falham**

- [ ] **Step 3: Implementar repositório SQLite**

Conteúdo de `adapters/repositorios/livro_repositorio_sqlite.py`:

```python
import sqlite3
from typing import List

from core.entities.livro import Livro
from core.use_cases.repositorio_livros import (
    LivroNaoEncontrado,
    LivroRepository,
)


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS livros (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo TEXT NOT NULL,
    autor TEXT NOT NULL,
    genero TEXT NOT NULL,
    preco REAL NOT NULL,
    ano INTEGER NOT NULL
);
"""


def criar_schema(conn: sqlite3.Connection) -> None:
    """Cria a tabela `livros` se não existir."""
    conn.execute(SCHEMA_SQL)
    conn.commit()


class LivroRepositorioSQLite(LivroRepository):
    """Implementa LivroRepository usando sqlite3 (stdlib).

    Mapeia entidades para linhas da tabela `livros`. Não conhece
    Flask, nem nada acima — só o domínio (Livro) e a porta.
    """

    def __init__(self, conn: sqlite3.Connection) -> None:
        if conn.row_factory is not sqlite3.Row:
            conn.row_factory = sqlite3.Row
        self._conn = conn

    def salvar(self, livro: Livro) -> Livro:
        if livro.id is None:
            cur = self._conn.execute(
                "INSERT INTO livros (titulo, autor, genero, preco, ano) "
                "VALUES (?, ?, ?, ?, ?)",
                (livro.titulo, livro.autor, livro.genero, livro.preco, livro.ano),
            )
            self._conn.commit()
            livro.id = cur.lastrowid
        else:
            self._conn.execute(
                "INSERT INTO livros (id, titulo, autor, genero, preco, ano) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (livro.id, livro.titulo, livro.autor, livro.genero,
                 livro.preco, livro.ano),
            )
            self._conn.commit()
        return livro

    def obter_por_id(self, livro_id: int) -> Livro:
        row = self._conn.execute(
            "SELECT id, titulo, autor, genero, preco, ano "
            "FROM livros WHERE id = ?",
            (livro_id,),
        ).fetchone()
        if row is None:
            raise LivroNaoEncontrado(f"livro com id={livro_id} não encontrado")
        return self._row_para_livro(row)

    def listar(self) -> List[Livro]:
        rows = self._conn.execute(
            "SELECT id, titulo, autor, genero, preco, ano FROM livros ORDER BY id"
        ).fetchall()
        return [self._row_para_livro(r) for r in rows]

    def atualizar(self, livro: Livro) -> Livro:
        if livro.id is None:
            raise LivroNaoEncontrado("não é possível atualizar livro sem id")
        cur = self._conn.execute(
            "UPDATE livros SET titulo=?, autor=?, genero=?, preco=?, ano=? "
            "WHERE id=?",
            (livro.titulo, livro.autor, livro.genero, livro.preco,
             livro.ano, livro.id),
        )
        self._conn.commit()
        if cur.rowcount == 0:
            raise LivroNaoEncontrado(f"livro com id={livro.id} não encontrado")
        return livro

    def deletar(self, livro_id: int) -> None:
        cur = self._conn.execute("DELETE FROM livros WHERE id = ?", (livro_id,))
        self._conn.commit()
        if cur.rowcount == 0:
            raise LivroNaoEncontrado(f"livro com id={livro_id} não encontrado")

    @staticmethod
    def _row_para_livro(row: sqlite3.Row) -> Livro:
        return Livro(
            id=row["id"],
            titulo=row["titulo"],
            autor=row["autor"],
            genero=row["genero"],
            preco=float(row["preco"]),
            ano=int(row["ano"]),
        )
```

- [ ] **Step 4: Rodar testes**

```bash
pytest tests/test_repositorio_sqlite.py
```

Expected: 8 passed.

- [ ] **Step 5: Rodar suite completa**

```bash
pytest
```

Expected: ~42 passed.

- [ ] **Step 6: Commit**

```bash
git add adapters/repositorios/livro_repositorio_sqlite.py tests/test_repositorio_sqlite.py
git commit -m "feat(adapters): repositório SQLite implementando porta LivroRepository"
```

---

## Task 11: Conexão SQLite + seed (frameworks/db)

**Files:**
- Create: `frameworks/db/sqlite_conn.py`

- [ ] **Step 1: Implementar módulo de conexão e seed**

Conteúdo de `frameworks/db/sqlite_conn.py`:

```python
import sqlite3
from pathlib import Path
from typing import Iterable

from core.entities.livro import Livro
from adapters.repositorios.livro_repositorio_sqlite import (
    LivroRepositorioSQLite,
    criar_schema,
)


CAMINHO_PADRAO_DB = Path(__file__).resolve().parent.parent.parent / "labclean.db"


SEED_LIVROS: list[dict] = [
    {"titulo": "Dom Casmurro", "autor": "Machado de Assis",
     "genero": "Romance", "preco": 39.90, "ano": 1899},
    {"titulo": "Memórias Póstumas de Brás Cubas", "autor": "Machado de Assis",
     "genero": "Romance", "preco": 42.50, "ano": 1881},
    {"titulo": "O Hobbit", "autor": "J.R.R. Tolkien",
     "genero": "Fantasia", "preco": 49.90, "ano": 1937},
    {"titulo": "Orgulho e Preconceito", "autor": "Jane Austen",
     "genero": "Romance", "preco": 35.00, "ano": 1813},
    {"titulo": "1984", "autor": "George Orwell",
     "genero": "Distopia", "preco": 44.90, "ano": 1949},
    {"titulo": "Cem Anos de Solidão", "autor": "Gabriel García Márquez",
     "genero": "Realismo Mágico", "preco": 59.90, "ano": 1967},
    {"titulo": "O Senhor dos Anéis", "autor": "J.R.R. Tolkien",
     "genero": "Fantasia", "preco": 89.90, "ano": 1954},
    {"titulo": "A Revolução dos Bichos", "autor": "George Orwell",
     "genero": "Sátira", "preco": 32.00, "ano": 1945},
]


def abrir_conexao(caminho: Path = CAMINHO_PADRAO_DB) -> sqlite3.Connection:
    """Abre conexão SQLite, cria schema, popula seed se vazio."""
    conn = sqlite3.connect(caminho, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    criar_schema(conn)
    _popular_seed_se_vazio(conn)
    return conn


def _popular_seed_se_vazio(conn: sqlite3.Connection) -> None:
    cur = conn.execute("SELECT COUNT(*) AS n FROM livros")
    if cur.fetchone()["n"] > 0:
        return
    repo = LivroRepositorioSQLite(conn)
    for dados in SEED_LIVROS:
        repo.salvar(Livro(**dados))
```

- [ ] **Step 2: Smoke test manual**

```bash
python -c "from frameworks.db.sqlite_conn import abrir_conexao; c = abrir_conexao(); print([dict(r) for r in c.execute('SELECT id, titulo FROM livros')])"
```

Expected: lista de 8 livros impressos. Um arquivo `labclean.db` é criado na raiz.

- [ ] **Step 3: Apagar o `labclean.db` recém-criado (não comitar)**

```bash
rm -f labclean.db
```

- [ ] **Step 4: Commit**

```bash
git add frameworks/db/sqlite_conn.py
git commit -m "feat(frameworks): conexão SQLite com schema e seed"
```

---

## Task 12: LivroController (TDD com Flask test_client)

**Files:**
- Create: `adapters/controllers/livro_controller.py`
- Create: `frameworks/web/rotas.py`
- Create: `frameworks/web/app.py`
- Create: `tests/test_controllers.py`

> Esta task é maior — controllers + rotas + app são interdependentes. Vamos escrever um app mínimo (sem templates ainda) que retorna JSON para que possamos testar via test_client. Templates virão na próxima task.

- [ ] **Step 1: Escrever testes de integração**

Conteúdo de `tests/test_controllers.py`:

```python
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
```

- [ ] **Step 2: Rodar testes — falham**

- [ ] **Step 3: Implementar controller**

Conteúdo de `adapters/controllers/livro_controller.py`:

```python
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
```

- [ ] **Step 4: Implementar `frameworks/web/rotas.py`**

Conteúdo:

```python
from flask import Blueprint, jsonify, redirect, render_template, request, url_for

from adapters.controllers.livro_controller import LivroController
from core.use_cases.repositorio_livros import LivroRepository


def criar_blueprint(repo: LivroRepository) -> Blueprint:
    bp = Blueprint(
        "livros", __name__,
        template_folder="templates",
        static_folder="static",
    )
    ctrl = LivroController(repo)

    def _is_htmx() -> bool:
        return request.headers.get("HX-Request") == "true"

    @bp.get("/")
    def index():
        ctx = ctrl.listar_view(request)
        return render_template("lista.html", **ctx)

    @bp.get("/api/livros")
    def listar_json():
        body, status = ctrl.listar_json(request)
        return jsonify(body), status

    @bp.get("/livros/novo")
    def form_novo():
        return render_template("form.html", livro=None, erro=None)

    @bp.post("/livros")
    def criar():
        body, status = ctrl.cadastrar(request)
        if status == 200:
            if _is_htmx():
                # devolve grid atualizado
                ctx = ctrl.listar_view(request)
                resp = render_template("partials/grid_livros.html", **ctx)
                return resp, 200, {"HX-Trigger": "livro-criado"}
            return redirect(url_for("livros.index"))
        # 422
        return render_template("form.html", livro=None, erro=body["erro"]), 422

    @bp.get("/livros/<int:livro_id>/editar")
    def form_editar(livro_id: int):
        body, status = ctrl.obter_para_form(livro_id)
        if status == 404:
            return render_template("404.html"), 404
        return render_template("form.html", livro=body["livro"], erro=None)

    @bp.post("/livros/<int:livro_id>/editar")
    def atualizar(livro_id: int):
        body, status = ctrl.atualizar(request, livro_id)
        if status == 200:
            if _is_htmx():
                ctx = ctrl.listar_view(request)
                return render_template("partials/grid_livros.html", **ctx), 200, \
                       {"HX-Trigger": "livro-atualizado"}
            return redirect(url_for("livros.index"))
        if status == 404:
            return render_template("404.html"), 404
        # 422
        body_form, _ = ctrl.obter_para_form(livro_id)
        return render_template(
            "form.html", livro=body_form.get("livro"), erro=body["erro"]
        ), 422

    @bp.post("/livros/<int:livro_id>/deletar")
    def deletar(livro_id: int):
        body, status = ctrl.deletar(livro_id)
        if status == 404:
            return render_template("404.html"), 404
        if _is_htmx():
            ctx = ctrl.listar_view(request)
            return render_template("partials/grid_livros.html", **ctx), 200, \
                   {"HX-Trigger": "livro-deletado"}
        return redirect(url_for("livros.index"))

    return bp
```

- [ ] **Step 5: Implementar `frameworks/web/app.py` (composition root)**

Conteúdo:

```python
from pathlib import Path
from typing import Optional

from flask import Flask

from core.use_cases.repositorio_livros import LivroRepository


def create_app(
    repositorio: Optional[LivroRepository] = None,
    modo_teste: bool = False,
) -> Flask:
    """Composition root: monta todas as dependências e retorna o app Flask.

    Em produção, `repositorio` é None → usa SQLite default.
    Em testes, passa-se um FakeLivroRepositorio.
    """
    if repositorio is None:
        from frameworks.db.sqlite_conn import abrir_conexao
        from adapters.repositorios.livro_repositorio_sqlite import (
            LivroRepositorioSQLite,
        )
        conn = abrir_conexao()
        repositorio = LivroRepositorioSQLite(conn)

    base_dir = Path(__file__).resolve().parent
    app = Flask(
        __name__,
        template_folder=str(base_dir / "templates"),
        static_folder=str(base_dir / "static"),
    )
    app.config["TESTING"] = modo_teste
    app.secret_key = "labclean-dev-key"  # protótipo educacional

    from frameworks.web.rotas import criar_blueprint
    app.register_blueprint(criar_blueprint(repositorio))

    return app
```

- [ ] **Step 6: Criar templates mínimos para testes não quebrarem**

Para os testes de controller passarem, precisamos pelo menos `lista.html`, `form.html`, `404.html` e `partials/grid_livros.html` existindo (mesmo que vazios — vão ser preenchidos na próxima task).

Criar `frameworks/web/templates/lista.html` (placeholder):

```html
<!doctype html>
<title>LabClean</title>
<h1>Lista (placeholder)</h1>
{% for l in livros %}<div>{{ l.titulo }}</div>{% endfor %}
```

Criar `frameworks/web/templates/form.html` (placeholder):

```html
<!doctype html>
<title>Form</title>
{% if erro %}<p>Erro: {{ erro }}</p>{% endif %}
<form method="post"></form>
```

Criar `frameworks/web/templates/404.html` (placeholder):

```html
<!doctype html>
<title>404</title>
<h1>Não encontrado</h1>
```

Criar `frameworks/web/templates/partials/grid_livros.html` (placeholder):

```html
{% for l in livros %}<div>{{ l.titulo }}</div>{% endfor %}
```

- [ ] **Step 7: Rodar testes de controllers**

```bash
pytest tests/test_controllers.py
```

Expected: 10 passed (3 listar + 2 cadastrar + 2 atualizar + 2 deletar + 1 filtrar).

- [ ] **Step 8: Rodar suite completa**

```bash
pytest
```

Expected: ~52 passed (1 smoke + 10 entity + 19 use cases + 4 presenter + 8 sqlite + 10 controllers).

- [ ] **Step 9: Commit**

```bash
git add adapters/controllers/livro_controller.py frameworks/web/rotas.py \
        frameworks/web/app.py frameworks/web/templates/ tests/test_controllers.py
git commit -m "feat(adapters,frameworks): controller, rotas e app Flask com testes de integração"
```

---

## Task 13: Layout base com Tailwind, dark mode e topbar

**Files:**
- Modify: `frameworks/web/templates/base.html` (criar)
- Create: `frameworks/web/static/app.js`

- [ ] **Step 1: Criar `frameworks/web/templates/base.html`**

```html
<!doctype html>
<html lang="pt-BR" class="h-full">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{% block titulo %}LabClean{% endblock %} • Arquitetura Clean</title>

  <!-- Inter font -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">

  <!-- Tailwind Play CDN -->
  <script src="https://cdn.tailwindcss.com"></script>
  <script>
    tailwind.config = {
      darkMode: 'class',
      theme: {
        extend: {
          fontFamily: { sans: ['Inter', 'system-ui', 'sans-serif'] },
        }
      }
    }
    // Aplica dark mode antes do paint para evitar flash
    if (localStorage.getItem('tema') === 'dark' ||
        (!localStorage.getItem('tema') && window.matchMedia('(prefers-color-scheme: dark)').matches)) {
      document.documentElement.classList.add('dark');
    }
  </script>

  <!-- HTMX -->
  <script src="https://unpkg.com/htmx.org@2.0.4" crossorigin="anonymous"></script>

  <style>
    body { font-family: 'Inter', system-ui, sans-serif; }
    [x-cloak] { display: none !important; }
  </style>
</head>
<body class="h-full bg-zinc-50 text-zinc-900 dark:bg-zinc-950 dark:text-zinc-100 antialiased transition-colors">

  <!-- Topbar -->
  <header class="sticky top-0 z-30 border-b border-zinc-200 dark:border-zinc-800
                 bg-white/80 dark:bg-zinc-950/80 backdrop-blur-md">
    <div class="max-w-6xl mx-auto px-4 py-3 flex items-center gap-4">
      <a href="{{ url_for('livros.index') }}" class="flex items-center gap-2 group">
        <span class="text-2xl">📚</span>
        <span class="font-bold text-lg tracking-tight">LabClean</span>
      </a>
      <span class="hidden sm:inline text-xs text-zinc-500 dark:text-zinc-400">
        Arquitetura Clean • Engenharia de Software
      </span>
      <div class="ml-auto flex items-center gap-2">
        <button id="toggle-tema"
                class="p-2 rounded-lg hover:bg-zinc-100 dark:hover:bg-zinc-800 transition-colors"
                aria-label="Alternar tema">
          <span class="dark:hidden">🌙</span>
          <span class="hidden dark:inline">☀️</span>
        </button>
      </div>
    </div>
  </header>

  <!-- Main -->
  <main class="max-w-6xl mx-auto px-4 py-8">
    {% block conteudo %}{% endblock %}
  </main>

  <!-- Toast container -->
  <div id="toast-container" class="fixed bottom-4 right-4 z-50 flex flex-col gap-2"></div>

  <script src="{{ url_for('livros.static', filename='app.js') }}"></script>
  {% block scripts %}{% endblock %}
</body>
</html>
```

- [ ] **Step 2: Criar `frameworks/web/static/app.js`**

```javascript
// Toggle de tema com persistência em localStorage
(function () {
  const btn = document.getElementById('toggle-tema');
  if (!btn) return;
  btn.addEventListener('click', () => {
    const isDark = document.documentElement.classList.toggle('dark');
    localStorage.setItem('tema', isDark ? 'dark' : 'light');
  });
})();

// Toast helper — disparado por evento HTMX ou chamada direta
function mostrarToast(mensagem, tipo = 'sucesso') {
  const container = document.getElementById('toast-container');
  const cores = {
    sucesso: 'bg-emerald-600 text-white',
    erro: 'bg-rose-600 text-white',
    info: 'bg-zinc-800 text-white',
  };
  const el = document.createElement('div');
  el.className = `${cores[tipo] || cores.info} px-4 py-3 rounded-lg shadow-lg
                  text-sm font-medium animate-[slide-in_0.2s_ease-out]
                  flex items-center gap-2`;
  el.textContent = mensagem;
  container.appendChild(el);
  setTimeout(() => {
    el.style.transition = 'opacity 0.3s';
    el.style.opacity = '0';
    setTimeout(() => el.remove(), 300);
  }, 3000);
}

// Liga eventos HX-Trigger emitidos pelo backend a toasts
document.body.addEventListener('livro-criado', () =>
  mostrarToast('Livro cadastrado com sucesso', 'sucesso')
);
document.body.addEventListener('livro-atualizado', () =>
  mostrarToast('Livro atualizado', 'sucesso')
);
document.body.addEventListener('livro-deletado', () =>
  mostrarToast('Livro removido', 'sucesso')
);

// Animação slide-in via Tailwind keyframes
const style = document.createElement('style');
style.textContent = `
  @keyframes slide-in {
    from { transform: translateX(100%); opacity: 0; }
    to   { transform: translateX(0);    opacity: 1; }
  }
`;
document.head.appendChild(style);
```

- [ ] **Step 3: Smoke check — rodar testes**

```bash
pytest
```

Expected: continuar ~52 passed (templates antigos placeholder ainda funcionam para testes de controller).

- [ ] **Step 4: Commit**

```bash
git add frameworks/web/templates/base.html frameworks/web/static/app.js
git commit -m "feat(frameworks): layout base com Tailwind, dark mode e topbar"
```

---

## Task 14: Templates da página principal (lista, grid, card, filtros)

**Files:**
- Modify: `frameworks/web/templates/lista.html` (substituir placeholder)
- Create: `frameworks/web/templates/partials/card_livro.html`
- Modify: `frameworks/web/templates/partials/grid_livros.html` (substituir placeholder)

- [ ] **Step 1: Substituir `frameworks/web/templates/lista.html`**

```html
{% extends "base.html" %}
{% block titulo %}Acervo{% endblock %}

{% block conteudo %}
<div class="flex items-end justify-between mb-6 flex-wrap gap-4">
  <div>
    <h1 class="text-3xl font-bold tracking-tight">Acervo</h1>
    <p class="text-sm text-zinc-500 dark:text-zinc-400 mt-1">
      {{ livros|length }} livro{{ '' if livros|length == 1 else 's' }}
      {% if filtros.titulo or filtros.autor or filtros.genero %}encontrado{{ '' if livros|length == 1 else 's' }} com os filtros{% endif %}
    </p>
  </div>
  <a href="{{ url_for('livros.form_novo') }}"
     class="inline-flex items-center gap-2 px-4 py-2 rounded-lg
            bg-indigo-600 hover:bg-indigo-700 text-white font-medium
            shadow-sm transition-colors">
    <span class="text-lg leading-none">+</span> Novo livro
  </a>
</div>

<!-- Barra de filtros -->
<form hx-get="{{ url_for('livros.index') }}"
      hx-target="#grid-container"
      hx-trigger="input changed delay:300ms from:input, change from:select, submit"
      hx-push-url="true"
      class="bg-white dark:bg-zinc-900 border border-zinc-200 dark:border-zinc-800
             rounded-xl p-4 mb-6 shadow-sm">
  <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
    <div class="lg:col-span-2">
      <label class="block text-xs font-medium text-zinc-600 dark:text-zinc-400 mb-1">
        Buscar título
      </label>
      <input type="text" name="titulo" value="{{ filtros.titulo }}"
             placeholder="Ex.: Hobbit"
             class="w-full px-3 py-2 rounded-lg border border-zinc-300 dark:border-zinc-700
                    bg-white dark:bg-zinc-950 text-sm
                    focus:outline-none focus:ring-2 focus:ring-indigo-500">
    </div>
    <div>
      <label class="block text-xs font-medium text-zinc-600 dark:text-zinc-400 mb-1">
        Autor
      </label>
      <select name="autor"
              class="w-full px-3 py-2 rounded-lg border border-zinc-300 dark:border-zinc-700
                     bg-white dark:bg-zinc-950 text-sm
                     focus:outline-none focus:ring-2 focus:ring-indigo-500">
        <option value="">Todos</option>
        {% for a in autores %}
          <option value="{{ a }}" {% if filtros.autor == a %}selected{% endif %}>{{ a }}</option>
        {% endfor %}
      </select>
    </div>
    <div>
      <label class="block text-xs font-medium text-zinc-600 dark:text-zinc-400 mb-1">
        Gênero
      </label>
      <select name="genero"
              class="w-full px-3 py-2 rounded-lg border border-zinc-300 dark:border-zinc-700
                     bg-white dark:bg-zinc-950 text-sm
                     focus:outline-none focus:ring-2 focus:ring-indigo-500">
        <option value="">Todos</option>
        {% for g in generos %}
          <option value="{{ g }}" {% if filtros.genero == g %}selected{% endif %}>{{ g }}</option>
        {% endfor %}
      </select>
    </div>
  </div>
  {% if filtros.titulo or filtros.autor or filtros.genero %}
    <div class="mt-3">
      <a href="{{ url_for('livros.index') }}"
         class="text-xs text-indigo-600 dark:text-indigo-400 hover:underline">
        ✕ Limpar filtros
      </a>
    </div>
  {% endif %}
</form>

<!-- Grid -->
<div id="grid-container">
  {% include "partials/grid_livros.html" %}
</div>
{% endblock %}
```

- [ ] **Step 2: Criar `frameworks/web/templates/partials/card_livro.html`**

```html
<article class="group bg-white dark:bg-zinc-900 rounded-xl border border-zinc-200
                dark:border-zinc-800 overflow-hidden shadow-sm hover:shadow-xl
                hover:-translate-y-0.5 transition-all duration-200 flex flex-col">
  <!-- Capa -->
  <div class="{{ livro.cor_capa }} aspect-[4/3] flex items-center justify-center">
    <span class="text-7xl font-serif font-bold text-white drop-shadow-md select-none">
      {{ livro.inicial }}
    </span>
  </div>

  <!-- Corpo -->
  <div class="p-4 flex-1 flex flex-col gap-2">
    <h3 class="font-semibold text-base leading-tight line-clamp-2">
      {{ livro.titulo }}
    </h3>
    <p class="text-sm text-zinc-600 dark:text-zinc-400">{{ livro.autor }}</p>

    <div class="flex items-center justify-between mt-auto pt-2">
      <div class="flex items-center gap-2 flex-wrap">
        <span class="inline-flex items-center px-2 py-0.5 rounded-md text-xs
                     bg-indigo-100 text-indigo-700
                     dark:bg-indigo-900/40 dark:text-indigo-300 font-medium">
          {{ livro.genero }}
        </span>
        <span class="text-xs text-zinc-500">{{ livro.ano }}</span>
      </div>
      <span class="font-semibold text-sm">{{ livro.preco_brl }}</span>
    </div>
  </div>

  <!-- Ações -->
  <div class="border-t border-zinc-200 dark:border-zinc-800 px-4 py-2
              flex items-center justify-end gap-1 bg-zinc-50 dark:bg-zinc-900/50">
    <a href="{{ url_for('livros.form_editar', livro_id=livro.id) }}"
       class="p-2 rounded-md hover:bg-zinc-200 dark:hover:bg-zinc-800
              text-zinc-600 dark:text-zinc-400 transition-colors"
       title="Editar">
      ✏️
    </a>
    <button hx-post="{{ url_for('livros.deletar', livro_id=livro.id) }}"
            hx-confirm="Excluir '{{ livro.titulo }}'? Essa ação não pode ser desfeita."
            hx-target="#grid-container"
            hx-swap="innerHTML"
            class="p-2 rounded-md hover:bg-rose-100 dark:hover:bg-rose-900/30
                   text-zinc-600 dark:text-zinc-400 hover:text-rose-600
                   dark:hover:text-rose-400 transition-colors"
            title="Excluir">
      🗑️
    </button>
  </div>
</article>
```

- [ ] **Step 3: Substituir `frameworks/web/templates/partials/grid_livros.html`**

```html
{% if livros and livros|length > 0 %}
  <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
    {% for livro in livros %}
      {% include "partials/card_livro.html" %}
    {% endfor %}
  </div>
{% else %}
  <div class="text-center py-16 px-4">
    <div class="text-6xl mb-3">📭</div>
    <h2 class="text-lg font-semibold mb-1">Nenhum livro encontrado</h2>
    <p class="text-sm text-zinc-500 dark:text-zinc-400 mb-4">
      Tente ajustar os filtros ou cadastre o primeiro livro.
    </p>
    <a href="{{ url_for('livros.form_novo') }}"
       class="inline-flex items-center gap-2 px-4 py-2 rounded-lg
              bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-medium">
      + Novo livro
    </a>
  </div>
{% endif %}
```

- [ ] **Step 4: Smoke check**

```bash
pytest
```

Expected: ~52 passed.

- [ ] **Step 5: Commit**

```bash
git add frameworks/web/templates/lista.html frameworks/web/templates/partials/
git commit -m "feat(frameworks): página principal com grid de cards e filtros HTMX"
```

---

## Task 15: Template do formulário (criar/editar)

**Files:**
- Modify: `frameworks/web/templates/form.html` (substituir placeholder)
- Modify: `frameworks/web/templates/404.html` (substituir placeholder)

- [ ] **Step 1: Substituir `frameworks/web/templates/form.html`**

```html
{% extends "base.html" %}
{% block titulo %}{{ 'Editar' if livro else 'Novo' }} livro{% endblock %}

{% block conteudo %}
<div class="max-w-lg mx-auto">
  <a href="{{ url_for('livros.index') }}"
     class="text-sm text-indigo-600 dark:text-indigo-400 hover:underline mb-4 inline-block">
    ← Voltar
  </a>

  <div class="bg-white dark:bg-zinc-900 rounded-xl border border-zinc-200
              dark:border-zinc-800 shadow-sm p-6">
    <h1 class="text-2xl font-bold mb-1">
      {{ 'Editar livro' if livro else 'Novo livro' }}
    </h1>
    <p class="text-sm text-zinc-500 dark:text-zinc-400 mb-6">
      {{ 'Atualize os dados abaixo.' if livro else 'Preencha os dados do livro.' }}
    </p>

    {% if erro %}
      <div class="mb-4 p-3 rounded-lg bg-rose-50 dark:bg-rose-900/30
                  border border-rose-200 dark:border-rose-800
                  text-sm text-rose-800 dark:text-rose-300">
        ⚠️ {{ erro }}
      </div>
    {% endif %}

    <form method="post"
          action="{{ url_for('livros.atualizar', livro_id=livro.id) if livro else url_for('livros.criar') }}"
          class="space-y-4">

      <div>
        <label class="block text-sm font-medium mb-1">Título</label>
        <input type="text" name="titulo" required
               value="{{ livro.titulo if livro else '' }}"
               class="w-full px-3 py-2 rounded-lg border border-zinc-300 dark:border-zinc-700
                      bg-white dark:bg-zinc-950
                      focus:outline-none focus:ring-2 focus:ring-indigo-500">
      </div>

      <div>
        <label class="block text-sm font-medium mb-1">Autor</label>
        <input type="text" name="autor" required
               value="{{ livro.autor if livro else '' }}"
               class="w-full px-3 py-2 rounded-lg border border-zinc-300 dark:border-zinc-700
                      bg-white dark:bg-zinc-950
                      focus:outline-none focus:ring-2 focus:ring-indigo-500">
      </div>

      <div>
        <label class="block text-sm font-medium mb-1">Gênero</label>
        <input type="text" name="genero" required
               value="{{ livro.genero if livro else '' }}"
               placeholder="Ex.: Romance, Fantasia, Ficção..."
               class="w-full px-3 py-2 rounded-lg border border-zinc-300 dark:border-zinc-700
                      bg-white dark:bg-zinc-950
                      focus:outline-none focus:ring-2 focus:ring-indigo-500">
      </div>

      <div class="grid grid-cols-2 gap-4">
        <div>
          <label class="block text-sm font-medium mb-1">Preço (R$)</label>
          <input type="number" name="preco" step="0.01" min="0" required
                 value="{{ '%.2f'|format(livro.preco) if livro else '' }}"
                 class="w-full px-3 py-2 rounded-lg border border-zinc-300 dark:border-zinc-700
                        bg-white dark:bg-zinc-950
                        focus:outline-none focus:ring-2 focus:ring-indigo-500">
        </div>
        <div>
          <label class="block text-sm font-medium mb-1">Ano</label>
          <input type="number" name="ano" min="1000" max="2100" required
                 value="{{ livro.ano if livro else '' }}"
                 class="w-full px-3 py-2 rounded-lg border border-zinc-300 dark:border-zinc-700
                        bg-white dark:bg-zinc-950
                        focus:outline-none focus:ring-2 focus:ring-indigo-500">
        </div>
      </div>

      <div class="flex items-center justify-end gap-3 pt-4">
        <a href="{{ url_for('livros.index') }}"
           class="px-4 py-2 rounded-lg text-sm font-medium
                  hover:bg-zinc-100 dark:hover:bg-zinc-800 transition-colors">
          Cancelar
        </a>
        <button type="submit"
                class="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700
                       text-white text-sm font-medium shadow-sm transition-colors">
          {{ 'Salvar alterações' if livro else 'Cadastrar livro' }}
        </button>
      </div>
    </form>
  </div>
</div>
{% endblock %}
```

- [ ] **Step 2: Substituir `frameworks/web/templates/404.html`**

```html
{% extends "base.html" %}
{% block titulo %}Não encontrado{% endblock %}

{% block conteudo %}
<div class="max-w-md mx-auto text-center py-16">
  <div class="text-7xl mb-4">🔎</div>
  <h1 class="text-2xl font-bold mb-2">Livro não encontrado</h1>
  <p class="text-zinc-500 dark:text-zinc-400 mb-6">
    O livro que você procura não está no acervo.
  </p>
  <a href="{{ url_for('livros.index') }}"
     class="inline-flex items-center gap-2 px-4 py-2 rounded-lg
            bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-medium">
    ← Voltar ao acervo
  </a>
</div>
{% endblock %}
```

- [ ] **Step 3: Smoke check**

```bash
pytest
```

Expected: ~52 passed.

- [ ] **Step 4: Commit**

```bash
git add frameworks/web/templates/form.html frameworks/web/templates/404.html
git commit -m "feat(frameworks): templates de formulário e 404 estilizados"
```

---

## Task 16: main.py + README + manual end-to-end

**Files:**
- Create: `main.py`
- Create: `README.md`

- [ ] **Step 1: Criar `main.py`**

```python
"""Entry point do LabClean.

Executar:
    python main.py

Servidor Flask sobe em http://localhost:5000.
"""
from frameworks.web.app import create_app


def main() -> None:
    app = create_app()
    app.run(host="127.0.0.1", port=5000, debug=True)


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Criar `README.md`**

````markdown
# LabClean — Protótipo de Arquitetura Clean

Terceiro protótipo da série da disciplina **Engenharia de Software** (Aula 7 — Arquitetura de Software). Implementa um CRUD de livros aplicando rigorosamente os princípios da **Clean Architecture** definidos por Robert C. Martin.

Os outros dois protótipos:
- [LabMVC](https://github.com/fnavai/LabMVC) — padrão Model-View-Controller
- [LabMulticamadas](https://github.com/fnavai/LabMulticamadas) — arquitetura em camadas (Apresentação, Aplicação, Negócio, Dados)

## A arquitetura

Quatro camadas concêntricas, com **regra de dependência unidirecional** (camadas externas dependem das internas; nunca o contrário):

```
┌─────────────────────────────────────────────────────────┐
│  frameworks/  (Flask, Jinja, SQLite connection)         │
│  ┌───────────────────────────────────────────────────┐  │
│  │  adapters/  (Controller, Repositório SQLite,      │  │
│  │             Presenter)                            │  │
│  │  ┌─────────────────────────────────────────────┐  │  │
│  │  │  core/use_cases/  (Cadastrar, Listar,       │  │  │
│  │  │                   Atualizar, Deletar,       │  │  │
│  │  │                   Filtrar — DIP via         │  │  │
│  │  │                   LivroRepository ABC)      │  │  │
│  │  │  ┌───────────────────────────────────────┐  │  │  │
│  │  │  │  core/entities/  (Livro + invariantes)│  │  │  │
│  │  │  └───────────────────────────────────────┘  │  │  │
│  │  └─────────────────────────────────────────────┘  │  │
│  └───────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

**Princípios aplicados:**
- **SRP** — cada use case em arquivo próprio, com uma única responsabilidade.
- **DIP** — use cases dependem da interface `LivroRepository`, nunca da implementação SQLite. O `FakeLivroRepositorio` em testes prova esse desacoplamento.
- **Regra de dependência** — `core/` não importa nada de `adapters/` nem `frameworks/`. Verifique com `grep`:
  ```bash
  grep -r "from adapters\|from frameworks" core/
  # (não deve retornar nada)
  ```

## Stack

- **Python 3.11+**, Flask, sqlite3 (stdlib)
- **Jinja2** templates + **Tailwind CSS** (via Play CDN) + **HTMX** (sem build step)
- **pytest** para testes

## Como rodar

```bash
# 1. Clonar e instalar deps
pip install -r requirements.txt

# 2. Subir o servidor
python main.py

# 3. Abrir http://localhost:5000
```

Na primeira execução, um arquivo `labclean.db` é criado na raiz com 8 livros de seed.

## Como testar

```bash
pytest
```

Cobertura atual: ~52 testes passando.

| Camada | Arquivo de teste | Foco |
|---|---|---|
| Entities | `tests/test_entities.py` | Invariantes do `Livro` |
| Use Cases | `tests/test_use_cases.py` | Cada use case com `FakeLivroRepositorio` |
| Adapters / Presenter | `tests/test_presenter.py` | Formatação para view |
| Adapters / Repositório | `tests/test_repositorio_sqlite.py` | CRUD round-trip em `:memory:` |
| Adapters / Controller | `tests/test_controllers.py` | Integração via `app.test_client()` |

**Os testes de use cases NÃO usam Flask nem SQLite** — provam que o núcleo é independente.

## Estrutura de pastas

```
labclean/
├── core/
│   ├── entities/livro.py
│   └── use_cases/
│       ├── repositorio_livros.py     # Porta (ABC)
│       ├── cadastrar_livro.py
│       ├── listar_livros.py
│       ├── obter_livro.py
│       ├── atualizar_livro.py
│       ├── deletar_livro.py
│       └── filtrar_livros.py
├── adapters/
│   ├── controllers/livro_controller.py
│   ├── repositorios/livro_repositorio_sqlite.py
│   └── presenters/livro_presenter.py
├── frameworks/
│   ├── web/         # Flask app, rotas, templates, static
│   └── db/          # Conexão SQLite + seed
├── tests/
└── main.py
```

## Funcionalidades

- ✅ Listar livros (grid responsivo)
- ✅ Cadastrar livro (formulário com validação)
- ✅ Editar livro
- ✅ Deletar livro (com confirmação)
- ✅ Filtrar por título (busca parcial), autor e gênero
- ✅ Dark mode com persistência
- ✅ Toasts de feedback
- ✅ Validação de domínio (preço ≥ 0, ano válido, campos obrigatórios)

## Domínio

Entidade `Livro`:

| Campo | Tipo | Restrição |
|---|---|---|
| `id` | int | autoincremento |
| `titulo` | str | obrigatório |
| `autor` | str | obrigatório |
| `genero` | str | obrigatório |
| `preco` | float | ≥ 0 |
| `ano` | int | 1000 ≤ ano ≤ ano corrente |

## Disciplina

Engenharia de Software — Universidade Presbiteriana Mackenzie
Prof. Dr. Rodrigo Juliani — Aula 7: Arquitetura de Software
````

- [ ] **Step 3: Suite final**

```bash
pytest
```

Expected: ~52 passed.

- [ ] **Step 4: Sobe servidor manualmente**

```bash
python main.py
```

Expected: `* Running on http://127.0.0.1:5000`. Servidor sobe sem warnings (exceto debug mode banner).

- [ ] **Step 5: Checklist manual end-to-end**

Abrir `http://localhost:5000` no navegador e verificar:

- [ ] Topbar com logo, subtítulo e botão de tema aparece.
- [ ] Grid mostra os 8 livros de seed com cards coloridos.
- [ ] Toggle dark/light funciona e persiste após reload.
- [ ] Buscar "hobbit" no campo título filtra para 1 resultado (sem reload, via HTMX).
- [ ] Selecionar autor "J.R.R. Tolkien" mostra 2 livros.
- [ ] "Limpar filtros" volta ao estado original.
- [ ] Botão "+ Novo livro" abre o form em página separada.
- [ ] Cadastrar livro válido redireciona para a lista, novo card aparece.
- [ ] Cadastrar com título vazio mostra erro inline na mesma página.
- [ ] Cadastrar com preço negativo mostra erro.
- [ ] Cadastrar com ano > atual mostra erro.
- [ ] Editar livro carrega form com dados, salva, redireciona.
- [ ] Deletar abre confirm do navegador; ao confirmar, card some sem reload e toast aparece.
- [ ] Cancelar delete mantém o livro.
- [ ] Acessar `/livros/9999/editar` mostra página 404 estilizada.
- [ ] Empty state: filtrar por algo inexistente mostra ilustração + CTA.

Se algum item falhar, criar uma nova task de bugfix antes de fechar.

- [ ] **Step 6: Commit final**

```bash
git add main.py README.md
git commit -m "feat: main.py entry point e README com docs da arquitetura"
```

---

## Task 17: Verificação final da regra de dependência

**Files:** nenhum (verificação)

- [ ] **Step 1: Verificar que `core/` não importa de `adapters/` nem `frameworks/`**

```bash
grep -r "from adapters" core/ ; grep -r "from frameworks" core/ ; grep -r "import adapters" core/ ; grep -r "import frameworks" core/
```

Expected: nenhuma saída.

- [ ] **Step 2: Verificar que `adapters/` não importa de `frameworks/`**

```bash
grep -r "from frameworks" adapters/ ; grep -r "import frameworks" adapters/
```

Expected: nenhuma saída.

- [ ] **Step 3: Verificar que entities/ não importa de use_cases/**

```bash
grep -r "from core.use_cases" core/entities/ ; grep -r "import core.use_cases" core/entities/
```

Expected: nenhuma saída.

- [ ] **Step 4: Suite final completa**

```bash
pytest -v
```

Expected: todos passam.

- [ ] **Step 5: Verificar critérios de "pronto" do design doc**

Abrir [`docs/superpowers/specs/2026-04-25-labclean-clean-architecture-design.md`](../specs/2026-04-25-labclean-clean-architecture-design.md), confirmar todos os checkboxes da seção "Critérios de pronto".

- [ ] **Step 6: Tag final + push (se houver remote)**

```bash
git log --oneline
# Se quiser tag:
# git tag -a v1.0 -m "Protótipo final - Clean Architecture"
```
