<h1 align="center">Library Manager</h1>
<p align="center">Sistema de gerenciamento de biblioteca em Python, com SQLite para persistência de dados.</p>
<p align="center"><strong>Em desenvolvimento · ainda sem API REST</strong></p>

> [!NOTE]
> Projeto em desenvolvimento. Há modelos, regras de validação, operações SQLite e uma interface de linha de comando (CLI) para usuários, livros e empréstimos.

<p align="center">
<picture>
<source media="(prefers-color-scheme: dark)" srcset="docs/images/capa-escuro.svg">
<img src="docs/images/capa-claro.svg" alt="Ilustração de livros em uma prateleira" width="100%">
</picture>
</p>

<h2>Funcionalidades disponíveis</h2>

<ul>
<li>Criar usuários e livros com validação pelos serviços</li>
<li>Inserir e consultar usuários e livros no SQLite</li>
<li>Registrar empréstimos, consultar empréstimos ativos e buscar por ID</li>
<li>Registrar devoluções, validando data e existência de empréstimo ativo</li>
<li>Validar nomes, normalizar e-mails e processar datas no formato <code>DD/MM/AAAA</code></li>
<li>Impedir contas duplicadas com o mesmo e-mail, mesmo com maiúsculas diferentes</li>
<li>Usar as funcionalidades pelo CLI no terminal</li>
</ul>

<h2>Arquitetura</h2>

<p>O registro das alterações de implementação está em <a href="docs/ALTERACOES.md"><code>docs/ALTERACOES.md</code></a>.</p>

<h3>Estrutura do projeto</h3>

<p align="center">
<picture>
<source media="(prefers-color-scheme: dark)" srcset="docs/images/estrutura-escuro.svg">
<img src="docs/images/estrutura-claro.svg" alt="Árvore do projeto com as pastas src/library_manager, tests e seus arquivos" width="100%">
</picture>
</p>

<h2>Como as camadas se conectam</h2>

<p align="center">
<picture>
<source media="(prefers-color-scheme: dark)" srcset="docs/images/camadas-escuro.svg">
<img src="docs/images/camadas-claro.svg" alt="Fluxo: CLI, Services, Database e SQLite" width="100%">
</picture>
</p>

<h2>Requisitos</h2>

<ul>
<li>Python 3.15 ou superior</li>
<li><a href="https://python-poetry.org/docs/">Poetry</a> para gerenciamento de dependências e ambiente</li>
</ul>

<h2>Instalação</h2>

<p>Clone o repositório e instale as dependências:</p>

```bash
git clone https://github.com/vittorguimaraes-git/library-manager-api.git
cd library-manager-api
poetry install
```

<p>O banco SQLite fica em <code>data/app.db</code>. Para criar o arquivo e as tabelas, execute:</p>

```bash
poetry run python -c "from library_manager.database.db import Database; Database().criar_tabelas()"
```

<p>O CLI cria as tabelas automaticamente ao iniciar. O arquivo pode ser aberto em ferramentas como o DB Browser for SQLite.</p>

<h2>Uso</h2>

<p>Depois de instalar o projeto com <code>poetry install</code>, inicie o CLI com:</p>

```bash
poetry run library-manager
```

<p>O menu permite:</p>
<ul>
<li>Cadastrar usuários e livros.</li>
<li>Registrar empréstimos e devoluções (datas no formato <code>DD/MM/AAAA</code>, que não podem ser futuras). O empréstimo é feito pelo ID do exemplar, exibido na busca de livros.</li>
<li>Buscar usuários por e-mail, livros por título e empréstimos ativos pelo ID do livro.</li>
<li>Consultar os registros das tabelas <code>usuarios</code>, <code>livros</code> e <code>emprestimos</code>.</li>
<li>Sair pelo menu, escolhendo a opção <code>0</code>.</li>
</ul>
<p>Entradas que precisam ser números inteiros, como o ano de publicação e o ID do livro, são validadas pelo CLI; se o valor não for numérico, ele informa o erro e retorna ao menu. <code>Ctrl+C</code> encerra o programa sem exibir traceback.</p>

<h3>Uso pelo código Python</h3>

```python
from library_manager import Services

services = Services()
services.criar_banco()
services.cadastrar_usuario("Maria Silva", "maria@example.com")
services.cadastrar_livro("1984", "George Orwell", 1949)
livros = services.buscar_livro("1984")
services.registrar_emprestimo("maria@example.com", livros[0].id, "18/12/2026")
```

<p>Os métodos de cadastro, empréstimo e devolução retornam <code>True</code> em sucesso e lançam exceções específicas derivadas de <code>ErroGerenciadorBiblioteca</code> quando uma regra de negócio é violada. A CLI captura essas exceções e exibe o tipo e a mensagem. <code>registrar_emprestimo()</code> recebe o ID do exemplar e informa se o usuário ou exemplar não existir ou se já houver um empréstimo ativo.</p>
<p><code>Services</code> aceita uma dependência de banco no construtor (<code>Services(database=...)</code>), permitindo substituir o banco em testes ou em outras configurações.</p>

<h3>Camada de persistência</h3>

<p>As operações de persistência estão em <code>library_manager.database.db.Database</code>. Cada instância pode receber um caminho de banco (<code>Database(path)</code>); sem caminho, usa <code>data/app.db</code>.</p>

<h3>Referência dos métodos</h3>

<p>Cada método abaixo mostra o nome, os parâmetros e o que devolve. Os parâmetros de data sempre seguem o formato <code>DD/MM/AAAA</code>.</p>

<p><strong>Classe <code>Services</code></strong> · regras de negócio</p>
<table>
<tr><th align="left" width="42%">Método</th><th align="left">Descrição</th></tr>
<tr>
<td valign="top"><code>criar_banco()</code></td>
<td><p>Cria as tabelas do banco, se ainda não existirem.</p></td>
</tr>
<tr>
<td valign="top"><code>cadastrar_usuario(nome, email)</code></td>
<td><ul><li><b>nome</b>: ao menos 2 caracteres; aceita letras, espaços, pontos, hífens e apóstrofos.</li><li><b>email</b>: e-mail do usuário, salvo em minúsculas e sem espaços externos.</li></ul><p>Retorna <code>True</code> ao gravar. Lança uma exceção específica se os dados forem inválidos, ou <code>UsuarioJaCadastrado</code> se o e-mail já estiver em uso.</p></td>
</tr>
<tr>
<td valign="top"><code>cadastrar_livro(titulo, autor, ano)</code></td>
<td><ul><li><b>titulo</b>: título do livro.</li><li><b>autor</b>: nome do autor.</li><li><b>ano</b>: inteiro maior que zero e não posterior ao ano atual.</li></ul><p>Retorna <code>True</code> ao gravar. Lança uma exceção específica se os dados forem inválidos.</p></td>
</tr>
<tr>
<td valign="top"><code>registrar_emprestimo(email_usuario, id_livro, data)</code></td>
<td><ul><li><b>email_usuario</b>: e-mail de um usuário cadastrado.</li><li><b>id_livro</b>: ID inteiro positivo do exemplar cadastrado.</li><li><b>data</b>: data do empréstimo, que não pode ser futura.</li></ul><p>Retorna <code>True</code> se registrar. Lança uma exceção específica para dados inválidos, usuário ou exemplar inexistente, ou empréstimo já ativo.</p></td>
</tr>
<tr>
<td valign="top"><code>registrar_devolucao(id_livro, data_devolucao)</code></td>
<td><ul><li><b>id_livro</b>: ID do livro emprestado.</li><li><b>data_devolucao</b>: data da devolução, que não pode ser futura nem anterior à do empréstimo.</li></ul><p>Retorna <code>True</code> em sucesso. Lança uma exceção específica se o ID ou data forem inválidos ou não houver empréstimo ativo.</p></td>
</tr>
<tr>
<td valign="top"><code>buscar_usuario(email)</code></td>
<td><p>Busca usuário pelo e-mail, ignorando maiúsculas e espaços externos. Retorna um <code>Usuario</code> ou <code>None</code> se não encontrar.</p></td>
</tr>
<tr>
<td valign="top"><code>buscar_livro(titulo)</code></td>
<td><p>Busca exemplares pelo título, sem diferenciar maiúsculas, e retorna uma lista de <code>Livro</code>; a lista fica vazia se não houver correspondências.</p></td>
</tr>
<tr>
<td valign="top"><code>buscar_emprestimo_ativo(id_livro)</code></td>
<td><p>Busca o empréstimo ativo do exemplar. Retorna um <code>Emprestimo</code> ou <code>None</code> se não encontrar.</p></td>
</tr>
<tr>
<td valign="top"><code>buscar(tabela)</code></td>
<td><p>Busca todos os registros da tabela permitida e retorna uma lista dos models correspondentes. O nome da tabela é normalizado; tabela desconhecida gera <code>TabelaInvalida</code>.</p></td>
</tr>
</table>

<p>Os IDs devem ser inteiros positivos até <code>2**63 - 1</code>, o maior inteiro aceito pelo SQLite; outros valores geram <code>IdInvalido</code>. No empréstimo, um ID que não seja inteiro gera <code>EmprestimoInvalido</code>.</p>

<p><strong>Classe <code>Database</code></strong> · operações SQLite</p>
<table>
<tr><th align="left" width="42%">Método</th><th align="left">Descrição</th></tr>
<tr>
<td valign="top"><code>buscar(nome_tabela)</code></td>
<td><p>Retorna uma lista de objetos do model correspondente à tabela permitida. Retorna uma lista vazia quando não há registros e <code>False</code> para tabela desconhecida.</p></td>
</tr>
<tr>
<td valign="top"><code>inserir_usuario(nome, email)</code></td>
<td><p>Grava um registro na tabela de usuários.</p></td>
</tr>
<tr>
<td valign="top"><code>buscar_usuario(email)</code></td>
<td><p>Procura um usuário pelo e-mail.</p><p>Retorna um <code>Usuario</code> ou <code>None</code>.</p></td>
</tr>
<tr>
<td valign="top"><code>inserir_livro(titulo, autor, ano_publicacao)</code></td>
<td><p>Grava um registro na tabela de livros.</p></td>
</tr>
<tr>
<td valign="top"><code>buscar_livro(titulo)</code></td>
<td><p>Procura livros pelo título, sem diferenciar maiúsculas de minúsculas.</p><p>Retorna uma lista de objetos <code>Livro</code>, vazia quando não há correspondências.</p></td>
</tr>
<tr>
<td valign="top"><code>buscar_livro_por_id(id_livro)</code></td>
<td><p>Procura um exemplar pelo ID. Retorna um <code>Livro</code> ou <code>None</code> se não encontrar.</p></td>
</tr>
<tr>
<td valign="top"><code>inserir_emprestimo(id_usuario, id_livro, emprestado_em)</code></td>
<td><p>Persiste os IDs do usuário e do livro e a data já validada no formato ISO.</p></td>
</tr>
<tr>
<td valign="top"><code>buscar_emprestimo_ativo(id_livro)</code></td>
<td><p>Procura o empréstimo em aberto de um livro.</p><p>Retorna um <code>Emprestimo</code> ou <code>None</code>.</p></td>
</tr>
<tr>
<td valign="top"><code>buscar_emprestimo_por_id(id_emprestimo)</code></td>
<td><p>Procura um empréstimo pelo seu ID, ativo ou já devolvido.</p><p>Retorna um <code>Emprestimo</code> ou <code>None</code>.</p></td>
</tr>
<tr>
<td valign="top"><code>retirar_emprestimo(id_emprestimo, data_devolucao)</code></td>
<td><p>Persiste a data ISO de devolução no empréstimo indicado.</p><p>Retorna <code>True</code> se algum registro foi atualizado, ou <code>False</code> se não foi encontrado empréstimo ativo.</p></td>
</tr>
</table>

<p>Erros do SQLite, como violações de unicidade ou de chave estrangeira, são propagados pelas operações de persistência.</p>

<h2>Testes</h2>

```bash
poetry run pytest --cov=library_manager --cov-report=term-missing
```

<p>Os testes cobrem o CLI, validações auxiliares, criação de usuários e livros e operações de busca e empréstimo em um banco SQLite temporário. Eles não alteram <code>data/app.db</code>.</p>

<h2>Qualidade e desenvolvimento</h2>

<ul>
<li><code>pytest</code> para testes automatizados</li>
<li><code>pytest-cov</code> para medir a cobertura dos testes</li>
<li><code>isort</code> para organização dos imports</li>
</ul>

<h2>Próximos passos</h2>

- [ ] Implementar uma API REST com FastAPI
- [x] Ampliar a cobertura dos testes
- [ ] Adicionar Docker e configuração de deploy

<h2>Origem</h2>

<p>O código inicial veio do repositório <a href="https://github.com/vittorguimaraes-git/academic-projects">academic-projects</a>, atualmente arquivado.</p>

<h2>Autor</h2>

<p>Vittor Guimarães · <a href="https://www.linkedin.com/in/vittor-guimar%C3%A3es-0b3a0b42a/">LinkedIn</a></p>
