# Alterações de implementação

Este documento registra as mudanças de código atualmente presentes no projeto.

## Metadados e pacote

- Adicionada uma descrição ao projeto no `pyproject.toml`.
- A interface pública do pacote exporta `User`, `Book`, `Loan` e `Services`.
- Removido `src/library_manager/database/database.py`, que continha apenas um esqueleto de classe. A implementação do banco está em `database/db.py`.

## Modelos e serviços

- A classe `ServicesUser` foi renomeada para `Services`; os testes de serviço usam esse nome.
- O serviço importa os modelos diretamente de `library_manager.models.models`, evitando importar o pacote principal.
- O construtor de `Book` não recebe mais o estado de disponibilidade.
- O parâmetro `borrowed_at` de `Loan` recebeu anotação de tipo `str`.

## Banco de dados

- O schema define as tabelas `usuarios`, `livros` e `emprestimos`.
- O e-mail do usuário passou a ser único.
- As colunas de usuário foram padronizadas para português (`nome`).
- As colunas de empréstimo agora declaram referências às tabelas de usuários e livros.
- Foram adicionados métodos para buscar usuários e livros e inserir usuários, livros e empréstimos.
- `buscar_livro` consulta pelo título e retorna o ano de publicação a partir da coluna correta.
- O arquivo SQLite é configurado em `data/app.db`; arquivos `.db` desse diretório são ignorados pelo Git.

## Testes

- Os testes de serviço importam e instanciam `Services`.
- Adicionado `tests/test_database.py`, com uma conexão SQLite em memória para os testes de banco.
