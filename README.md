# Library Manager

Sistema de gerenciamento de biblioteca em Python, utilizando SQLite para persistência de dados.

> **Status:** projeto em reestruturação. A arquitetura em camadas já foi iniciada e os testes automatizados estão configurados. Ainda não há interface de linha de comando nem API REST disponível.

## Funcionalidades planejadas

- Cadastro e consulta de usuários
- Cadastro e consulta de livros
- Registro de empréstimos e devoluções
- Validação de dados de entrada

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
poetry run python -c "from library_manager.database.db import Database; Database.criar_tabelas()"
```

O arquivo pode ser aberto em ferramentas como o DB Browser for SQLite.

## Uso

Atualmente, o projeto não possui um executável ou interface REST. Os componentes podem ser utilizados por meio dos módulos Python existentes. Por exemplo, para validar e criar um usuário em memória:

```python
from library_manager import Services

usuario = Services.criar_usuario("Maria Silva", "maria@example.com")
```

A inicialização da aplicação ainda está em desenvolvimento. As tabelas são criadas pelo método `Database.criar_tabelas()`.

## Testes

Execute a suíte de testes com:

```bash
poetry run pytest
```

Os testes cobrem validações auxiliares, regras de criação de usuários e operações básicas com o banco de dados em memória.

## Qualidade e desenvolvimento

As ferramentas de desenvolvimento incluem:

- `pytest` para testes automatizados
- `isort` para organização dos imports

## Próximos passos

- [ ] Disponibilizar uma interface de linha de comando
- [ ] Implementar uma API REST com FastAPI
- [ ] Completar as operações de empréstimos e devoluções
- [ ] Ampliar a cobertura dos testes
- [ ] Adicionar Docker e configuração de deploy

## Origem

O código inicial veio do repositório [academic-projects](https://github.com/vittorguimaraes-git/academic-projects), atualmente arquivado.

## Autor

Vittor Guimarães · [LinkedIn](https://www.linkedin.com/in/vittor-guimar%C3%A3es-0b3a0b42a/)