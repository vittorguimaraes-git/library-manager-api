# Library Manager

Sistema de gerenciamento de biblioteca em Python, utilizando SQLite para persistência de dados.

> **Status:** projeto em desenvolvimento. Há modelos, regras de validação, operações SQLite e uma interface de linha de comando (CLI) para usuários, livros e empréstimos. Ainda não há API REST.

## Funcionalidades disponíveis

- Criar usuários e livros com validação pelos serviços
- Inserir e consultar usuários e livros no SQLite
- Registrar empréstimos, consultar empréstimos ativos e buscar por ID
- Registrar devoluções, validando data e existência de empréstimo ativo
- Validar nomes e processar datas no formato `DD/MM/AAAA`
- Usar as funcionalidades pelo CLI no terminal

## Arquitetura

O registro das alterações de implementação está em [`docs/ALTERACOES.md`](docs/ALTERACOES.md).

```text
src/library_manager/
├── cli.py      # interface de linha de comando
├── database/   # conexão e operações SQLite
├── models/     # entidades Usuario, Livro e Emprestimo
├── services/   # regras de negócio
└── utils/      # validações auxiliares

tests/
├── test_database.py
├── test_cli.py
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

O CLI cria as tabelas automaticamente ao iniciar. O arquivo pode ser aberto em ferramentas como o DB Browser for SQLite.

## Uso

Depois de instalar o projeto com `poetry install`, inicie o CLI com:

```bash
poetry run library-manager
```

O menu permite:

- Cadastrar usuários e livros.
- Registrar empréstimos e devoluções (datas no formato `DD/MM/AAAA`).
- Buscar usuários por e-mail, livros por título e empréstimos ativos pelo ID do livro.
- Consultar os registros das tabelas `usuarios`, `livros` e `emprestimos`.
- Sair pelo menu, escolhendo a opção `0`.

Entradas que precisam ser números inteiros, como o ano de publicação e o ID do livro, são validadas pelo CLI; se o valor não for numérico, ele informa o erro e retorna ao menu.

Os serviços também podem ser utilizados diretamente pelos módulos Python:

```python
from library_manager import Services

services = Services()
services.criar_banco()
services.cadastrar_usuario("Maria Silva", "maria@example.com")
services.cadastrar_livro("1984", "George Orwell", 1949)
services.registrar_emprestimo("maria@example.com", "1984", "18/12/2026")
```

`cadastrar_usuario()` e `cadastrar_livro()` retornam `True` após persistir os dados e `False` se a validação falhar. `registrar_emprestimo()` retorna `True` se o empréstimo for registrado e `False` se os dados forem inválidos, o usuário/livro não existir ou o livro já estiver emprestado. `registrar_devolucao(id_livro, data)` registra a devolução do empréstimo ativo daquele livro; a data deve estar no formato `DD/MM/AAAA` e não pode ser anterior à data do empréstimo.

`Services` aceita uma dependência de banco no construtor (`Services(database=...)`), permitindo substituir o banco em testes ou em outras configurações.

As operações de persistência estão em `library_manager.database.db.Database`. Cada instância pode receber um caminho de banco (`Database(path)`); sem caminho, usa `data/app.db`.

- `inserir_usuario(nome, email)` e `inserir_livro(titulo, autor, ano_publicacao)` gravam registros.
- `buscar_usuario(email)` e `buscar_livro(titulo)` procuram pelo e-mail e título; retornam objetos `Usuario` e `Livro`, respectivamente, ou `None`. A busca de livro não diferencia maiúsculas de minúsculas.
- `inserir_emprestimo(email_usuario, titulo_livro, data)` recebe a data como `DD/MM/AAAA` e retorna `True` quando registra o empréstimo. Retorna `False` se o usuário ou livro não existir, a data for inválida ou o livro já tiver empréstimo ativo.
- `buscar_emprestimo_ativo(id_livro)` retorna o objeto `Emprestimo` ativo do livro ou `None`.
- `buscar_emprestimo_por_id(id_emprestimo)` retorna o objeto `Emprestimo` pelo ID, esteja ativo ou devolvido, ou `None`.
- `retirar_emprestimo(id_livro, data)` registra a devolução do empréstimo ativo e retorna `True` em sucesso ou `False` se não houver empréstimo ativo ou a data for inválida.

Erros do SQLite, como violações de unicidade ou de chave estrangeira, são propagados pelas operações de persistência.

## Testes

Execute a suíte de testes com:

```bash
poetry run pytest
```

Os testes cobrem o CLI, validações auxiliares, criação de usuários e livros e operações de busca e empréstimo em um banco SQLite temporário. Eles não alteram `data/app.db`.

## Qualidade e desenvolvimento

As ferramentas de desenvolvimento incluem:

- `pytest` para testes automatizados
- `isort` para organização dos imports

## Próximos passos

- [ ] Implementar uma API REST com FastAPI
- [ ] Ampliar a cobertura dos testes
- [ ] Adicionar Docker e configuração de deploy

## Origem

O código inicial veio do repositório [academic-projects](https://github.com/vittorguimaraes-git/academic-projects), atualmente arquivado.

## Autor

Vittor Guimarães · [LinkedIn](https://www.linkedin.com/in/vittor-guimar%C3%A3es-0b3a0b42a/)