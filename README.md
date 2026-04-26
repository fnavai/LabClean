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
