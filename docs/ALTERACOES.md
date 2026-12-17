# Implementação atual

Este documento descreve os componentes e comportamentos presentes no código.

## Organização

- `src/library_manager/models/models.py` define os modelos `User`, `Book` e `Loan`.
- `src/library_manager/services/services.py` define `Services`, responsável pela criação validada de usuários e livros.
- `src/library_manager/database/db.py` define `Database`, com conexão, schema e operações SQLite.
- `src/library_manager/utils/utils.py` contém validação de nomes e conversão de datas.
- `tests/` contém testes dos serviços, utilitários e operações de banco.

O pacote exporta `User`, `Book`, `Loan` e `Services` em `library_manager`. O acesso ao banco é feito por `library_manager.database.db.Database`.

## Banco de dados

- O arquivo padrão é `data/app.db`; a pasta `data` é criada pelo módulo do banco e arquivos `.db` nela são ignorados pelo Git.
- `Database.criar_tabelas()` cria `usuarios`, `livros` e `emprestimos`, com e-mail único e chaves estrangeiras para os empréstimos.
- `inserir_usuario()` e `inserir_livro()` persistem registros; `buscar_usuario()` e `buscar_livro()` retornam dicionários ou `None`.
- `buscar_emprestimo(id_livro)` consulta somente empréstimos ainda não devolvidos.
- `inserir_emprestimo(usuario, titulo_livro, data)` valida a existência do usuário e do livro, a data e a ausência de outro empréstimo ativo. A data de entrada usa `DD/MM/AAAA` e é gravada no SQLite em formato ISO (`AAAA-MM-DD`). O método retorna `True` em caso de sucesso e `False` quando uma dessas validações, falha.
- As conexões são fechadas ao final de cada operação; as transações são controladas pelo gerenciador de contexto da conexão.

## Validações e testes

- `Services.criar_usuario()` retorna um `User` ou `None` se os campos ou as validações falharem.
- `Services.criar_livro()` retorna um `Book` ou `None` se os campos ou as validações falharem.
- `validar_nome()` verifica caracteres especiais e números; `processar_data()` converte datas de `DD/MM/AAAA` para `datetime.date` ou retorna `None`.
- Os testes de banco usam um arquivo SQLite temporário configurado por teste, sem compartilhar ou modificar o banco padrão do projeto.

Ainda não há interface de linha de comando, API REST nem operação para registrar devoluções.
