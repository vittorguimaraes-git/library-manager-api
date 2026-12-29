# Implementação atual

Este documento resume a estrutura e os comportamentos disponíveis no projeto.

## Organização

- `src/library_manager/models/models.py` define os modelos `Usuario`, `Livro` e `Emprestimo`.
- `src/library_manager/services/services.py` define `Services`, que valida entradas e coordena as operações da aplicação.
- `src/library_manager/database/db.py` define `Database`, responsável pelo schema e pela persistência SQLite.
- `src/library_manager/cli.py` implementa a interface de linha de comando e encaminha as operações para `Services`.
- `src/library_manager/utils/utils.py` contém validação de nomes, normalização de e-mails e conversão de datas.
- `tests/` contém testes do CLI, serviços, utilitários e banco de dados.

O pacote `library_manager` exporta `Usuario`, `Livro`, `Emprestimo` e `Services`.

## Banco de dados

- O caminho padrão é `data/app.db`. `Database(path)` permite fornecer outro caminho, como o arquivo temporário usado nos testes.
- `Database.criar_tabelas()` cria as tabelas `usuarios`, `livros` e `emprestimos`. E-mails são únicos e empréstimos têm chaves estrangeiras para usuários e livros.
- `buscar(nome_tabela)` retorna uma lista de instâncias de `Usuario`, `Livro` ou `Emprestimo`, conforme a tabela; para nome não reconhecido, retorna `False`.
- `buscar_usuario(email)` retorna um `Usuario` ou `None`; `buscar_livro(titulo)` retorna uma lista de `Livro`, vazia quando não há correspondências. A busca de livro não diferencia maiúsculas de minúsculas.
- `buscar_livro_por_id(id_livro)` retorna o `Livro` correspondente ao exemplar, ou `None`.
- `buscar_emprestimo_ativo(id_livro)` retorna o `Emprestimo` ativo do livro, ou `None`. `buscar_emprestimo_por_id(id_emprestimo)` também encontra empréstimos já devolvidos.
- `inserir_usuario()` e `inserir_livro()` persistem registros. Títulos mantêm a capitalização original; `buscar_livro()` ignora diferenças de caixa usando comparação Unicode.
- `inserir_emprestimo(id_usuario, id_livro, emprestado_em)` persiste os IDs e a data ISO previamente validados pelos serviços.
- `retirar_emprestimo(id_emprestimo, data_devolucao)` persiste a data ISO de devolução no empréstimo informado e retorna se uma linha foi atualizada.
- As conexões são fechadas ao final de cada operação, e as transações são controladas pelo contexto da conexão.

## Serviços e validações

- `Services.cadastrar_usuario()` exige nome com ao menos 2 caracteres e e-mail válido. O e-mail é normalizado antes de ser salvo; se já estiver em uso, mesmo com maiúsculas diferentes, lança `UsuarioJaCadastrado`.
- `Services.cadastrar_livro()` exige título e autor não vazios e ano inteiro, maior que zero e não posterior ao ano atual.
- Os dois cadastros retornam `True` em sucesso e lançam exceções específicas derivadas de `ErroGerenciadorBiblioteca` se os dados forem inválidos.
- `Services.registrar_emprestimo()` recebe o e-mail do usuário e o ID do exemplar, no lugar do título, pois pode haver vários exemplares com o mesmo título. Valida os tipos, campos obrigatórios e a data, que não pode ser futura, e lança exceções específicas se usuário ou exemplar não existirem ou se o exemplar já estiver emprestado.
- `Services.registrar_devolucao()` exige ID de livro inteiro positivo, data válida, não futura nem anterior ao empréstimo, além de um empréstimo ativo; violações lançam exceções específicas.
- IDs de livro acima de `MAX_ID` (`2**63 - 1`, o maior inteiro aceito pelo SQLite) geram `IdInvalido` no empréstimo, na devolução e na busca de empréstimo ativo.
- `buscar_usuario()` e `buscar_emprestimo_ativo()` retornam `None` quando não há registro correspondente; `buscar_livro()` retorna uma lista vazia. Todas lançam exceções específicas quando os parâmetros são inválidos.
- `Services.buscar()` valida o nome da tabela e retorna os registros; a exibição desses dados é responsabilidade do CLI.
- `validar_nome()` exige ao menos uma letra e aceita espaços, pontos, hífens e apóstrofos como separadores; números e outros caracteres são rejeitados. `normalizar_email()` remove espaços externos e converte para minúsculas. `processar_data()` converte `DD/MM/AAAA` para `datetime.date` ou retorna `None`.
- Os testes usam arquivos SQLite temporários e não compartilham o banco padrão `data/app.db`.

## Interface de linha de comando

- Execute `poetry run library-manager` para iniciar o CLI. O comando é registrado em `pyproject.toml` e requer a instalação do projeto com `poetry install`.
- Ao iniciar, o CLI cria as tabelas do banco padrão e apresenta opções para cadastrar usuários e livros; registrar empréstimos e devoluções; buscar usuário por e-mail, livro por título e empréstimo ativo pelo ID do livro; consultar as tabelas `usuarios`, `livros` e `emprestimos`; ou sair pela opção `0`.
- O CLI coleta os dados no terminal e delega validações e operações a `Services`. Datas devem ser informadas no formato `DD/MM/AAAA`; entradas não numéricas para ano e ID são informadas ao usuário e retornam ao menu. Exceções de domínio derivadas de `ErroGerenciadorBiblioteca` são capturadas e apresentadas no terminal com o tipo e a mensagem.
- O empréstimo é registrado pelo ID do exemplar. A busca por título lista todos os exemplares encontrados.
- `Ctrl+C` ou o fim da entrada encerram o CLI sem traceback. Falhas do domínio ao inicializar o banco são informadas antes de o programa encerrar.
- As operações de cadastro, empréstimo e devolução exibem uma mensagem de sucesso ou falha. As buscas exibem os dados encontrados ou informam quando não há resultado.

O projeto ainda não possui API REST.
