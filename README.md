# Library Manager

Sistema de biblioteca em Python com SQLite: cadastro de livros e usuários, empréstimos e devoluções.

> **Status:** em reestruturação. O projeto está sendo refeito com ambiente reproduzível, testes automatizados e arquitetura em camadas. Depois disso, ganhará uma API REST.

## Funcionalidades

- Cadastro e consulta de livros
- Cadastro de usuários
- Registro de empréstimos e devoluções

## Requisitos

- Python 3.15 ou superior
- [Poetry](https://python-poetry.org/docs/) para gerenciar o ambiente e as dependências

## Instalação

1. Clone o repositório:
   ```
   git clone https://github.com/vittorguimaraes-git/library-manager-api.git
   cd library-manager-api
   ```
2. Instale as dependências (isso também instala o pytest):
   ```
   poetry install
   ```

## Uso

Em desenvolvimento.

## Testes

Ainda não há testes. Quando existirem, rode com:

```
poetry run pytest
```

## Próximos passos

- [ ] Testes automatizados com pytest
- [ ] Organização em camadas (models, repository e services)
- [ ] API REST com FastAPI
- [ ] Docker e deploy

## Origem

O código inicial veio do repositório [academic-projects](https://github.com/vittorguimaraes-git/academic-projects), hoje arquivado.

## Autor

Vittor Guimarães · [LinkedIn](https://www.linkedin.com/in/vittor-guimar%C3%A3es-0b3a0b42a/)