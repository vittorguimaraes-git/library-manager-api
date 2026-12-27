# Implementação atual

Este documento resume a estrutura e os comportamentos disponíveis no projeto.

## Organização

- `src/library_manager/models/models.py` define os modelos `Usuario`, `Livro` e `Emprestimo`.
- `src/library_manager/services/services.py` define `Services`, que valida entradas e coordena as operações da aplicação.
- `src/library_manager/database/db.py` define `Database`, responsável pelo schema e pela persistência SQLite.
- `src/library_manager/cli.py` implementa a interface de linha de comando e encaminha as operações para `Services`.
- `src/library_manager/utils/utils.py` contém validação de nomes, conversão de datas e exibição de registros.
- `tests/` contém testes do CLI, serviços, utilitários e banco de dados.

O pacote `library_manager` exporta `Usuario`, `Livro`, `Emprestimo` e `Services`.

## Banco de dados

- O caminho padrão é `data/app.db`. `Database(path)` permite fornecer outro caminho, como o arquivo temporário usado nos testes.
- `Database.criar_tabelas()` cria as tabelas `usuarios`, `livros` e `emprestimos`. E-mails são únicos e empréstimos têm chaves estrangeiras para usuários e livros.
- `buscar(nome_tabela)` retorna as linhas da tabela permitida; para nome não reconhecido, retorna `False`.
- `buscar_usuario(email)` e `buscar_livro(titulo)` retornam instâncias de `Usuario` e `Livro`, ou `None`. A busca de livro não diferencia maiúsculas de minúsculas.
- `buscar_emprestimo_ativo(id_livro)` retorna o `Emprestimo` ativo do livro, ou `None`. `buscar_emprestimo_por_id(id_emprestimo)` também encontra empréstimos já devolvidos.
- `inserir_usuario()` e `inserir_livro()` persistem registros. Títulos mantêm a capitalização original; `buscar_livro()` ignora diferenças de caixa usando comparação Unicode.
- `inserir_emprestimo(email_usuario, titulo_livro, data)` valida a existência do usuário e do livro, o formato da data (`DD/MM/AAAA`) e se o livro já tem empréstimo ativo. Retorna `True` em sucesso ou `False` quando uma validação falha; a data é persistida em ISO (`AAAA-MM-DD`).
- `retirar_emprestimo(id_livro, data)` registra a devolução do empréstimo ativo e retorna `True` em sucesso ou `False` se não houver empréstimo ativo ou a data não puder ser processada.
- As conexões são fechadas ao final de cada operação, e as transações são controladas pelo contexto da conexão.

## Serviços e validações

- `Services.cadastrar_usuario()` valida nome e e-mail; `Services.cadastrar_livro()` valida título, autor e ano. Ambos retornam `True` em sucesso e lançam exceções específicas derivadas de `ErroGerenciadorBiblioteca` se os dados forem inválidos.
- `Services.registrar_emprestimo()` valida os tipos, campos obrigatórios e formato da data, e lança exceções específicas se usuário ou livro não existirem ou se o livro já estiver emprestado.
- `Services.registrar_devolucao()` exige ID de livro inteiro positivo, data válida e não anterior ao empréstimo, além de um empréstimo ativo; violações lançam exceções específicas.
- Buscas retornam `None` quando não há registro correspondente e lançam exceções específicas quando os parâmetros são inválidos.
- `validar_nome()` rejeita números e caracteres especiais. `processar_data()` converte `DD/MM/AAAA` para `datetime.date` ou retorna `None`.
- Os testes usam arquivos SQLite temporários e não compartilham o banco padrão `data/app.db`.

## Interface de linha de comando

- Execute `poetry run library-manager` para iniciar o CLI. O comando é registrado em `pyproject.toml` e requer a instalação do projeto com `poetry install`.
- Ao iniciar, o CLI cria as tabelas do banco padrão e apresenta opções para cadastrar usuários e livros; registrar empréstimos e devoluções; buscar usuário por e-mail, livro por título e empréstimo ativo pelo ID do livro; consultar as tabelas `usuarios`, `livros` e `emprestimos`; ou sair pela opção `0`.
- O CLI coleta os dados no terminal e delega validações e operações a `Services`. Datas devem ser informadas no formato `DD/MM/AAAA`; entradas não numéricas para ano e ID são informadas ao usuário e retornam ao menu. Exceções de domínio derivadas de `ErroGerenciadorBiblioteca` são capturadas e apresentadas no terminal.
- As operações de cadastro, empréstimo e devolução exibem uma mensagem de sucesso ou falha. As buscas exibem os dados encontrados ou informam quando não há resultado.

O projeto ainda não possui API REST.
