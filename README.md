# Library Manager

Sistema de gerenciamento de biblioteca em Python, utilizando SQLite para persistência de dados.

> **Status:** projeto em desenvolvimento. Há modelos, regras de validação e operações SQLite para usuários, livros e empréstimos. Ainda não há interface de linha de comando nem API REST.

## Funcionalidades disponíveis

- Criar usuários e livros com validação pelos serviços
- Inserir e consultar usuários e livros no SQLite
- Registrar empréstimos e consultar o empréstimo ativo de um livro
- Validar nomes e processar datas no formato `DD/MM/AAAA`

O fluxo de devolução de livros ainda não está implementado.

## Arquitetura

O registro das alterações de implementação está em [`docs/ALTERACOES.md`](docs/ALTERACOES.md).

```text
src/library_manager/
├── database/   # conexão e operações SQLite
├── models/     # entidades User, Book e Loan
├── services/   # regras de negócio
└── utils/      # validações auxiliares

tests/
├── test_database.py
├── test_services.py
└── test_utils.py
```

## Requisitos

- Python 3.15 ou superior
- [Poetry](https://python-poetry.org/docs/) para gerenciamento de dependências e ambiente

## Instalação

Clone o repositório e instale as dependências:

```bash
git clone https://github.com/vittorguimaraes-git/library-manager-api.git
cd library-manager-api
poetry install
```

O banco SQLite fica em `data/app.db`. Para criar o arquivo e as tabelas, execute:

```bash
poetry run python -c "from library_manager.database.db import Database; Database().criar_tabelas()"
```

O arquivo pode ser aberto em ferramentas como o DB Browser for SQLite.

## Uso

Os componentes podem ser utilizados pelos módulos Python existentes. Os serviços validam os dados e persistem os registros:

```python
from library_manager import Services

services = Services()
services.criar_banco()
services.cadastrar_usuario("Maria Silva", "maria@example.com")
services.cadastrar_livro("1984", "George Orwell", 1949)
services.registrar_emprestimo("maria@example.com", "1984", "18/12/2026")
```

`cadastrar_usuario()` e `cadastrar_livro()` retornam `True` após persistir os dados e `False` se a validação falhar. `registrar_emprestimo()` retorna `True` se o empréstimo for registrado e `False` se os dados forem inválidos, o usuário/livro não existir ou o livro já estiver emprestado.

`Services` aceita uma dependência de banco no construtor (`Services(database=...)`), permitindo substituir o banco em testes ou em outras configurações.

As operações de persistência estão em `library_manager.database.db.Database`. Cada instância pode receber um caminho de banco (`Database(path)`); sem caminho, usa `data/app.db`.

- `inserir_usuario(nome, email)` e `inserir_livro(titulo, autor, ano_publicacao)` gravam registros.
- `buscar_usuario(email)` e `buscar_livro(titulo)` procuram pelo e-mail e título exatos; retornam objetos `User` e `Book`, respectivamente, ou `None`.
- `inserir_emprestimo(email_usuario, titulo_livro, data)` recebe a data como `DD/MM/AAAA` e retorna `True` quando registra o empréstimo. Retorna `False` se o usuário ou livro não existir, a data for inválida ou o livro já tiver empréstimo ativo.
- `buscar_emprestimo(id_livro)` retorna o empréstimo ativo do livro ou `None`.

Erros do SQLite, como violações de unicidade ou de chave estrangeira, são propagados pelas operações de persistência.

## Testes

Execute a suíte de testes com:

```bash
poetry run pytest
```

Os testes cobrem validações auxiliares, criação de usuários e livros e operações de busca e empréstimo em um banco SQLite temporário. Eles não alteram `data/app.db`.

## Qualidade e desenvolvimento

As ferramentas de desenvolvimento incluem:

- `pytest` para testes automatizados
- `isort` para organização dos imports

## Próximos passos

- [ ] Disponibilizar uma interface de linha de comando
- [ ] Implementar uma API REST com FastAPI
- [ ] Implementar o fluxo de devolução de livros
- [ ] Ampliar a cobertura dos testes
- [ ] Adicionar Docker e configuração de deploy

## Origem

O código inicial veio do repositório [academic-projects](https://github.com/vittorguimaraes-git/academic-projects), atualmente arquivado.

## Autor

Vittor Guimarães · [LinkedIn](https://www.linkedin.com/in/vittor-guimar%C3%A3es-0b3a0b42a/)