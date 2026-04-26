# LabClean — Protótipo de Arquitetura Clean

**Data:** 2026-04-25
**Autor:** Vitor Sciuto (com Claude)
**Disciplina:** Engenharia de Software — Aula 7 (Arquitetura de Software)
**Repositório (planejado):** `fnavai/labclean`

## Contexto

Terceiro e último protótipo da série de exercícios de arquitetura de software da Aula 7 (Mackenzie). Os anteriores demonstraram **MVC** ([fnavai/LabMVC](https://github.com/fnavai/LabMVC)) e **Multicamadas** ([fnavai/LabMulticamadas](https://github.com/fnavai/LabMulticamadas)) — ambos com escopo enxuto (apenas filtragem de livros) e dados em memória.

Este protótipo é o **final** e deve ser o mais polido. Diferenciais em relação aos anteriores:

- **CRUD completo** (cadastrar, listar, obter, atualizar, deletar, filtrar)
- **Persistência real** (SQLite)
- **Front-end moderno** (Tailwind + HTMX, dark mode)
- **Aplicação rigorosa** dos princípios da Clean Architecture (regra de dependência, DIP, SRP)
- **Cobertura de testes** por camada, provando o desacoplamento

## Domínio

Mantemos o domínio dos labs anteriores: **acervo de livros**.

Entidade `Livro` com os campos:

| Campo | Tipo | Restrição |
|---|---|---|
| `id` | int | autoincremento, opcional na criação |
| `titulo` | str | obrigatório, não vazio |
| `autor` | str | obrigatório, não vazio |
| `genero` | str | obrigatório, não vazio |
| `preco` | float | ≥ 0 |
| `ano` | int | 1000 ≤ ano ≤ ano corrente |

## Stack tecnológica

| Camada | Tecnologia | Motivo |
|---|---|---|
| Linguagem | Python 3.11+ | Consistência com labs anteriores |
| Web framework | Flask | Consistência; minimalista, ideal para isolar a Clean |
| Persistência | SQLite (stdlib `sqlite3`) | Real, zero-setup, bom para protótipo |
| Templates | Jinja2 | Nativo do Flask |
| CSS | Tailwind via CDN (Play CDN) | Visual moderno sem build step |
| Interatividade | HTMX | Cria/edita/deleta sem reload, sem SPA |
| Testes | pytest | Padrão dos labs anteriores |

## Arquitetura — As 4 camadas

Conforme o material da aula, a Clean Architecture organiza o código em camadas concêntricas com **regra de dependência unidirecional**: camadas externas dependem das internas, **nunca o contrário**.

### Camada 1 — Entities (núcleo)

Localização: `core/entities/`

Contém a entidade `Livro` como `@dataclass`. Não depende de nada externo (nem Flask, nem SQLite, nem Pydantic). As invariantes do domínio (preço ≥ 0, ano válido) são validadas no `__post_init__`.

**Arquivos:**
- `core/entities/livro.py`

### Camada 2 — Use Cases (regras de aplicação)

Localização: `core/use_cases/`

Cada caso de uso é um arquivo isolado (SRP). Todos recebem uma instância de `LivroRepository` (interface abstrata) por injeção — nunca importam o SQLite diretamente. Esse é o **DIP** em ação: a lógica depende da abstração, não da implementação.

**Arquivos:**
- `core/use_cases/repositorio_livros.py` — `class LivroRepository(ABC)` com métodos `salvar`, `obter_por_id`, `listar`, `atualizar`, `deletar`
- `core/use_cases/cadastrar_livro.py` — recebe dados, valida, chama `repo.salvar`
- `core/use_cases/listar_livros.py` — retorna todos os livros
- `core/use_cases/obter_livro.py` — busca por id, lança `LivroNaoEncontrado`
- `core/use_cases/atualizar_livro.py` — busca, atualiza campos, persiste
- `core/use_cases/deletar_livro.py` — busca, deleta
- `core/use_cases/filtrar_livros.py` — filtros por título/autor/gênero (case-insensitive, partial match)
- `core/use_cases/excecoes.py` — `LivroNaoEncontrado`, `LivroInvalido`

### Camada 3 — Interface Adapters

Localização: `adapters/`

Traduz entre o mundo externo (HTTP, SQL) e o núcleo. **Nada do Flask vaza para os use cases.**

**Arquivos:**
- `adapters/controllers/livro_controller.py` — recebe `flask.Request`, chama use cases, retorna `Response`. Concentra parsing de form e mapeamento de exceções para HTTP status.
- `adapters/repositorios/livro_repositorio_sqlite.py` — implementa `LivroRepository` usando `sqlite3`. Faz mapping `Row → Livro` e `Livro → INSERT/UPDATE`.
- `adapters/presenters/livro_presenter.py` — converte `Livro` em `dict` formatado para a view (preço em BRL, etc.).

### Camada 4 — Frameworks & Drivers

Localização: `frameworks/`

Detalhes de infraestrutura. É onde o Flask, SQLite e templates vivem.

**Arquivos:**
- `frameworks/web/app.py` — **composition root**: cria Flask app, abre conexão SQLite, instancia `LivroRepositorioSQLite`, injeta no controller, registra blueprints. **Único lugar onde tudo se encontra.**
- `frameworks/web/rotas.py` — define blueprint, mapeia rotas para métodos do controller.
- `frameworks/web/templates/` — Jinja templates.
- `frameworks/web/static/app.js` — JS mínimo (toggle dark mode, toasts).
- `frameworks/db/sqlite_conn.py` — abre conexão, executa schema/migration inicial, faz seed de dados.

## Estrutura de pastas final

```
labclean/
├── core/
│   ├── __init__.py
│   ├── entities/
│   │   ├── __init__.py
│   │   └── livro.py
│   └── use_cases/
│       ├── __init__.py
│       ├── repositorio_livros.py
│       ├── excecoes.py
│       ├── cadastrar_livro.py
│       ├── listar_livros.py
│       ├── obter_livro.py
│       ├── atualizar_livro.py
│       ├── deletar_livro.py
│       └── filtrar_livros.py
├── adapters/
│   ├── __init__.py
│   ├── controllers/
│   │   ├── __init__.py
│   │   └── livro_controller.py
│   ├── repositorios/
│   │   ├── __init__.py
│   │   └── livro_repositorio_sqlite.py
│   └── presenters/
│       ├── __init__.py
│       └── livro_presenter.py
├── frameworks/
│   ├── __init__.py
│   ├── web/
│   │   ├── __init__.py
│   │   ├── app.py
│   │   ├── rotas.py
│   │   ├── templates/
│   │   │   ├── base.html
│   │   │   ├── lista.html
│   │   │   ├── form.html
│   │   │   └── partials/
│   │   │       ├── card_livro.html
│   │   │       ├── grid_livros.html
│   │   │       ├── modal_confirmar.html
│   │   │       └── toast.html
│   │   └── static/
│   │       └── app.js
│   └── db/
│       ├── __init__.py
│       └── sqlite_conn.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── fakes/
│   │   ├── __init__.py
│   │   └── fake_livro_repositorio.py
│   ├── test_entities.py
│   ├── test_use_cases.py
│   ├── test_repositorio_sqlite.py
│   └── test_controllers.py
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Fluxo de uma requisição (exemplo: cadastrar livro)

1. Usuário envia `POST /livros` com form data.
2. Flask roteia para `LivroController.cadastrar(request)`.
3. Controller faz parsing do form (`request.form`), monta dict.
4. Controller invoca `CadastrarLivro(repo).executar(dados)`.
5. Use case constrói `Livro` (`@dataclass` valida invariantes no `__post_init__`).
6. Use case chama `repo.salvar(livro)`.
7. `LivroRepositorioSQLite.salvar` executa `INSERT`, retorna entidade com `id`.
8. Use case retorna a entidade ao controller.
9. Controller passa para `LivroPresenter.para_view(livro)` e renderiza partial Jinja.
10. HTMX troca o conteúdo do grid no front sem reload, dispara toast.

## Regra de dependência — verificação

| De ↓ → Para → | `core/entities` | `core/use_cases` | `adapters` | `frameworks` |
|---|---|---|---|---|
| `core/entities` | — | ❌ | ❌ | ❌ |
| `core/use_cases` | ✅ | — | ❌ | ❌ |
| `adapters` | ✅ | ✅ | — | ❌ |
| `frameworks` | ✅ | ✅ | ✅ | — |

**Reforço pelo lint:** o README explicará a regra; opcionalmente, um teste pode usar `import-linter` ou inspeção de `ast` para garantir que ninguém quebra a regra. Para escopo de protótipo, fica documentado.

## Design da UI

**Paleta:**
- Light: `bg-zinc-50`, texto `text-zinc-900`, accent `indigo-600`.
- Dark: `bg-zinc-950`, texto `text-zinc-100`, accent `indigo-400`.

**Tipografia:** Inter (via Google Fonts).

**Topbar:**
- Logo "📚 **LabClean**" à esquerda.
- Subtítulo discreto: "Arquitetura Clean • Engenharia de Software".
- Toggle dark/light no canto direito.

**Tela principal — Lista (`/`):**

```
┌──────────────────────────────────────────────────────────┐
│ 📚 LabClean                              [☀/🌙]          │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  Acervo                              [+ Novo livro]      │
│                                                          │
│  [🔍 Buscar título...] [▼ Autor] [▼ Gênero] [Limpar]    │
│                                                          │
│  ┌──────┐ ┌──────┐ ┌──────┐                             │
│  │  D   │ │  M   │ │  H   │   ← cards com inicial      │
│  │ Dom  │ │ Mem. │ │ Hob. │     colorida + dados        │
│  │ ...  │ │ ...  │ │ ...  │                             │
│  └──────┘ └──────┘ └──────┘                             │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

**Card de livro:**
- Topo: bloco colorido (60×80) com inicial do título em fonte serif grande. Cor derivada do hash do título (consistente).
- Título em `font-semibold text-lg`.
- Autor em `text-sm text-zinc-500`.
- Linha de metadata: badge do gênero (chip indigo claro) + ano + preço em BRL.
- Footer com ícones discretos: ✏️ editar, 🗑️ deletar.
- Hover: `shadow-md` → `shadow-xl`, `translate-y-[-2px]`.

**Formulário (criar/editar):**
- Card centrado, max-w-lg.
- Inputs com `rounded-lg border-zinc-300 focus:ring-indigo-500`.
- Erros inline em vermelho abaixo do campo.
- Botões: `Salvar` (indigo solid) + `Cancelar` (ghost).

**Modal de deletar:**
- Overlay escuro semi-transparente.
- Card centrado: "Excluir 'Dom Casmurro'?" + texto de aviso + botões `Excluir` (vermelho) + `Cancelar`.
- Acionado e fechado via HTMX.

**Toasts:**
- Fixed bottom-right.
- Verde para sucesso, vermelho para erro.
- Auto-dismiss em 3s. Anima slide-in.

**Empty state:**
- Quando não há livros ou filtros não retornam nada: ícone grande + texto "Nenhum livro encontrado" + botão de ação.

## Estratégia de testes

| Arquivo | Cobre | Mecanismo |
|---|---|---|
| `test_entities.py` | Invariantes de `Livro` | Construção válida; raises em preço negativo, ano fora do range, campos vazios |
| `test_use_cases.py` | Cada use case isoladamente | `FakeLivroRepositorio` em memória (lista). **Prova que use cases não dependem de SQLite/Flask** |
| `test_repositorio_sqlite.py` | Implementação SQLite | `sqlite3.connect(":memory:")`, CRUD round-trip, schema correto |
| `test_controllers.py` | Roteamento e integração | `app.test_client()`, status codes, redirects, formulários |

**Meta de cobertura:** 100% em `core/`, alta em `adapters/`. O `frameworks/web/templates/` não é testado unitariamente (validado manualmente via servidor rodando).

**Fixture central** em `conftest.py`:
- `fake_repo`: instância de `FakeLivroRepositorio`.
- `sqlite_repo`: `LivroRepositorioSQLite` com conexão `:memory:`.
- `client`: `app.test_client()` com fake repo injetado.

## Seed de dados

8 livros (4 dos labs anteriores + 4 novos) populados na primeira execução se a tabela estiver vazia:

1. Dom Casmurro — Machado de Assis — Romance — 1899
2. Memórias Póstumas de Brás Cubas — Machado de Assis — Romance — 1881
3. O Hobbit — J.R.R. Tolkien — Fantasia — 1937
4. Orgulho e Preconceito — Jane Austen — Romance — 1813
5. 1984 — George Orwell — Distopia — 1949
6. Cem Anos de Solidão — Gabriel García Márquez — Realismo Mágico — 1967
7. O Senhor dos Anéis — J.R.R. Tolkien — Fantasia — 1954
8. A Revolução dos Bichos — George Orwell — Sátira — 1945

Preços plausíveis (R$ 30–80).

## Tratamento de erros

| Erro | Onde | Resposta HTTP |
|---|---|---|
| `LivroInvalido` (validação de entity) | `__post_init__` da entity | 422 + form re-render com erros |
| `LivroNaoEncontrado` | `obter/atualizar/deletar` | 404 |
| Erro inesperado | qualquer lugar | 500 + log + toast |

## Decisões deliberadas / não-fazeres

- **Sem ORM** (SQLAlchemy) — `sqlite3` direto. Mais código manual, mas torna explícito o mapping entity↔persistência e mantém a Clean Architecture nítida (sem dependência transversa de ORM).
- **Sem build step** (sem npm/webpack) — Tailwind via Play CDN, HTMX via CDN. Trade-off: depende de internet, mas simplicidade vence para protótipo.
- **Sem autenticação** — fora do escopo educacional aqui. O protótipo é monousuário.
- **Sem paginação** — 8–20 livros, grid simples basta.
- **Sem `import-linter`** — a regra de dependência é documentada e revisada manualmente; a estrutura de pastas torna violações óbvias.

## Critérios de "pronto"

- [ ] Servidor Flask sobe em `localhost:5000` sem warnings.
- [ ] Página inicial mostra grid de 8 livros bem renderizado.
- [ ] Criar, editar, deletar e filtrar funcionam end-to-end no navegador.
- [ ] Dark mode funcional com persistência em `localStorage`.
- [ ] Todos os testes passam (`pytest` na raiz).
- [ ] Cobertura `core/` = 100%.
- [ ] Nenhum import de `frameworks/` em `core/` ou `adapters/`.
- [ ] Nenhum import de `adapters/` em `core/`.
- [ ] README explica a arquitetura, como rodar e como testar.
