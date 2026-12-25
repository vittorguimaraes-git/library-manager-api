<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Library Manager</title>
<style>
  :root { --bg:#faf8f5; --card:#ffffff; --text:#2b2b2b; --muted:#6b6b6b; --accent:#8a4b2a; --accent-soft:#f3e7de; --code:#f1efec; --border:#e6e1da; }
  @media (prefers-color-scheme: dark) {
    :root { --bg:#1b1a19; --card:#242220; --text:#ece8e3; --muted:#a6a09a; --accent:#e0a383; --accent-soft:#3a2d25; --code:#2c2a28; --border:#3a3633; }
  }
  * { box-sizing: border-box; }
  body { margin:0; background:var(--bg); color:var(--text); font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; line-height:1.6; }
  main { max-width: 820px; margin: 0 auto; padding: 48px 24px 64px; }
  header.hero { background: var(--card); border:1px solid var(--border); border-radius:16px; padding:36px 32px; margin-bottom:32px; }
  h1 { font-size: 2.2rem; margin:0 0 8px; letter-spacing:-0.02em; }
  .tagline { color: var(--muted); margin:0 0 20px; font-size:1.05rem; }
  .status { display:inline-block; background: var(--accent-soft); color: var(--accent); padding:6px 12px; border-radius:999px; font-size:0.9rem; font-weight:600; }
  section { background: var(--card); border:1px solid var(--border); border-radius:14px; padding:28px 30px; margin-bottom:22px; }
  h2 { font-size:1.4rem; margin:0 0 14px; color: var(--accent); }
  h3 { font-size:1.05rem; margin:22px 0 8px; }
  ul { padding-left: 1.2rem; margin: 0; }
  li { margin: 6px 0; }
  p { margin: 10px 0; }
  code { background: var(--code); padding: 2px 6px; border-radius: 6px; font-size: 0.92em; font-family: ui-monospace, SFMono-Regular, Consolas, monospace; }
  pre { background: var(--code); padding: 16px 18px; border-radius: 10px; overflow-x: auto; border:1px solid var(--border); }
  pre code { background: none; padding: 0; font-size: 0.9rem; }
  .tree { font-family: ui-monospace, SFMono-Regular, Consolas, monospace; font-size:0.9rem; white-space: pre; }
  .checklist li { list-style: none; margin-left: 0; }
  .checklist li::before { content: "☐ "; color: var(--accent); }
  table { width:100%; border-collapse: collapse; margin-top: 10px; font-size:0.95rem; }
  th, td { text-align:left; padding:10px 12px; border-bottom:1px solid var(--border); vertical-align: top; }
  th { color: var(--muted); font-weight:600; font-size:0.85rem; text-transform: uppercase; letter-spacing:0.04em; }
  .callout { border-left: 4px solid var(--accent); background: var(--accent-soft); padding: 14px 18px; border-radius: 8px; margin: 14px 0; }
  a { color: var(--accent); }
  .methods { display:grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-top: 12px; }
  .method { background: var(--bg); border:1px solid var(--border); border-radius: 12px; padding: 16px 18px; min-width: 0; }
  .method .sig { display:block; font-size: 0.92rem; font-weight: 600; color: var(--accent); background: none; padding: 0; margin-bottom: 6px; }
  .method p { margin: 6px 0; font-size: 0.95rem; }
  .method ul { font-size: 0.93rem; padding-left: 1.1rem; }
  .method .ret { color: var(--muted); font-size: 0.9rem; }
  .group-title { font-size: 1rem; margin: 22px 0 4px; color: var(--text); }
  @media (max-width: 640px) { .methods { grid-template-columns: 1fr; } }
  section, header.hero, main { min-width: 0; }
  p, li, td, th, code { overflow-wrap: anywhere; }
  .illus { display:block; width:100%; height:auto; margin: 0 0 20px; }
  .illus-small { display:block; width:100%; height:auto; margin: 18px 0 6px; }
  footer { color: var(--muted); font-size: 0.9rem; text-align:center; margin-top: 36px; }
</style>
</head>
<body>
<main>

<header class="hero">
  <h1>Library Manager</h1>
  <p class="tagline">Sistema de gerenciamento de biblioteca em Python, com SQLite para persistência de dados.</p>
  <span class="status">Em desenvolvimento · ainda sem API REST</span>
  <div class="callout">Projeto em desenvolvimento. Há modelos, regras de validação, operações SQLite e uma interface de linha de comando (CLI) para usuários, livros e empréstimos.</div>
  <svg class="illus" viewBox="0 0 760 150" role="img" aria-label="Ilustração de livros em uma prateleira">
    <rect x="0" y="0" width="760" height="150" rx="12" style="fill:var(--accent-soft)"/>
    <rect x="40" y="120" width="680" height="10" rx="3" style="fill:var(--accent)"/>
    <rect x="70" y="30" width="22" height="90" rx="2" fill="#8a4b2a"/>
    <rect x="96" y="44" width="22" height="76" rx="2" fill="#c99a6b"/>
    <rect x="122" y="24" width="22" height="96" rx="2" fill="#5d7a6b"/>
    <rect x="148" y="38" width="22" height="82" rx="2" fill="#3f5f7a"/>
    <rect x="174" y="30" width="22" height="90" rx="2" fill="#b5655a"/>
    <rect x="200" y="50" width="22" height="70" rx="2" fill="#d8c3a5"/>
    <rect x="226" y="26" width="22" height="94" rx="2" fill="#8a4b2a"/>
    <rect x="266" y="34" width="22" height="86" rx="2" fill="#5d7a6b"/>
    <rect x="292" y="42" width="22" height="78" rx="2" fill="#c99a6b"/>
    <rect x="318" y="28" width="22" height="92" rx="2" fill="#3f5f7a"/>
    <rect x="344" y="46" width="22" height="74" rx="2" fill="#d8c3a5"/>
    <rect x="370" y="32" width="22" height="88" rx="2" fill="#b5655a"/>
    <rect x="420" y="36" width="22" height="84" rx="2" fill="#8a4b2a"/>
    <rect x="446" y="24" width="22" height="96" rx="2" fill="#c99a6b"/>
    <rect x="472" y="44" width="22" height="76" rx="2" fill="#5d7a6b"/>
    <rect x="498" y="30" width="22" height="90" rx="2" fill="#3f5f7a"/>
    <rect x="524" y="40" width="22" height="80" rx="2" fill="#d8c3a5"/>
    <rect x="550" y="28" width="22" height="92" rx="2" fill="#b5655a"/>
    <g transform="translate(612 62) rotate(-18)">
      <rect x="0" y="0" width="22" height="58" rx="2" fill="#8a4b2a"/>
    </g>
    <rect x="660" y="58" width="22" height="62" rx="2" fill="#5d7a6b"/>
    <rect x="686" y="48" width="22" height="72" rx="2" fill="#c99a6b"/>
  </svg>
</header>

<section>
  <h2>Funcionalidades disponíveis</h2>
  <ul>
    <li>Criar usuários e livros com validação pelos serviços</li>
    <li>Inserir e consultar usuários e livros no SQLite</li>
    <li>Registrar empréstimos, consultar empréstimos ativos e buscar por ID</li>
    <li>Registrar devoluções, validando data e existência de empréstimo ativo</li>
    <li>Validar nomes e processar datas no formato <code>DD/MM/AAAA</code></li>
    <li>Usar as funcionalidades pelo CLI no terminal</li>
  </ul>
</section>

<section>
  <h2>Arquitetura</h2>
  <p>O registro das alterações de implementação está em <a href="docs/ALTERACOES.md"><code>docs/ALTERACOES.md</code></a>.</p>
  <h3>Estrutura do projeto</h3>
  <svg class="illus-small" viewBox="0 0 760 420" role="img" aria-label="Árvore do projeto com as pastas src/library_manager, tests e seus arquivos">
    <rect x="0" y="0" width="760" height="420" rx="12" style="fill:var(--code)"/>
    <g style="stroke:var(--border);stroke-width:2" fill="none">
      <line x1="30" y1="50" x2="30" y2="392"/>
      <line x1="30" y1="70" x2="44" y2="70"/>
      <line x1="30" y1="96" x2="76" y2="96"/>
      <line x1="30" y1="124" x2="76" y2="124"/>
      <line x1="30" y1="152" x2="76" y2="152"/>
      <line x1="30" y1="180" x2="76" y2="180"/>
      <line x1="30" y1="208" x2="76" y2="208"/>
      <line x1="30" y1="236" x2="76" y2="236"/>
      <line x1="30" y1="276" x2="44" y2="276"/>
      <line x1="30" y1="304" x2="76" y2="304"/>
      <line x1="30" y1="332" x2="76" y2="332"/>
      <line x1="30" y1="360" x2="76" y2="360"/>
      <line x1="30" y1="388" x2="76" y2="388"/>
    </g>
    <text x="16" y="36" style="fill:var(--text);font:700 15px ui-monospace, Consolas, monospace">library-manager-api/</text>
    <rect x="44" y="58" width="14" height="11" rx="2" style="fill:var(--accent)"/>
    <text x="64" y="70" style="fill:var(--accent);font:700 14px ui-monospace, Consolas, monospace">src/library_manager/</text>
    <text x="84" y="100" style="fill:var(--text);font:14px ui-monospace, Consolas, monospace">cli.py</text>
    <text x="260" y="100" style="fill:var(--muted);font:13px system-ui">interface de linha de comando</text>
    <text x="84" y="128" style="fill:var(--accent);font:700 14px ui-monospace, Consolas, monospace">database/</text>
    <text x="260" y="128" style="fill:var(--muted);font:13px system-ui">conexão e operações SQLite</text>
    <text x="84" y="156" style="fill:var(--accent);font:700 14px ui-monospace, Consolas, monospace">exceptions/</text>
    <text x="260" y="156" style="fill:var(--muted);font:13px system-ui">erros da biblioteca (ErroGerenciadorBiblioteca)</text>
    <text x="84" y="184" style="fill:var(--accent);font:700 14px ui-monospace, Consolas, monospace">models/</text>
    <text x="260" y="184" style="fill:var(--muted);font:13px system-ui">entidades Usuario, Livro e Emprestimo</text>
    <text x="84" y="212" style="fill:var(--accent);font:700 14px ui-monospace, Consolas, monospace">services/</text>
    <text x="260" y="212" style="fill:var(--muted);font:13px system-ui">regras de negócio</text>
    <text x="84" y="240" style="fill:var(--accent);font:700 14px ui-monospace, Consolas, monospace">utils/</text>
    <text x="260" y="240" style="fill:var(--muted);font:13px system-ui">validações auxiliares</text>
    <rect x="44" y="264" width="14" height="11" rx="2" style="fill:var(--accent)"/>
    <text x="64" y="280" style="fill:var(--accent);font:700 14px ui-monospace, Consolas, monospace">tests/</text>
    <text x="84" y="308" style="fill:var(--text);font:14px ui-monospace, Consolas, monospace">test_database.py</text>
    <text x="84" y="336" style="fill:var(--text);font:14px ui-monospace, Consolas, monospace">test_cli.py</text>
    <text x="84" y="364" style="fill:var(--text);font:14px ui-monospace, Consolas, monospace">test_services.py</text>
    <text x="84" y="392" style="fill:var(--text);font:14px ui-monospace, Consolas, monospace">test_utils.py</text>
  </svg>
</section>

<section>
  <h2>Como as camadas se conectam</h2>
  <svg class="illus-small" viewBox="0 0 760 190" role="img" aria-label="Fluxo: CLI, Services, Database e SQLite">
    <defs>
      <marker id="ah" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" style="fill:var(--accent)"/></marker>
    </defs>
    <rect x="20" y="55" width="135" height="70" rx="12" style="fill:var(--accent-soft);stroke:var(--accent);stroke-width:1.5"/>
    <text x="87" y="85" text-anchor="middle" style="fill:var(--text);font:600 16px system-ui">CLI</text>
    <text x="87" y="106" text-anchor="middle" style="fill:var(--muted);font:12px system-ui">cli.py</text>
    <rect x="215" y="55" width="135" height="70" rx="12" style="fill:var(--accent-soft);stroke:var(--accent);stroke-width:1.5"/>
    <text x="282" y="85" text-anchor="middle" style="fill:var(--text);font:600 16px system-ui">Services</text>
    <text x="282" y="106" text-anchor="middle" style="fill:var(--muted);font:12px system-ui">services/</text>
    <rect x="410" y="55" width="135" height="70" rx="12" style="fill:var(--accent-soft);stroke:var(--accent);stroke-width:1.5"/>
    <text x="477" y="85" text-anchor="middle" style="fill:var(--text);font:600 16px system-ui">Database</text>
    <text x="477" y="106" text-anchor="middle" style="fill:var(--muted);font:12px system-ui">database/</text>
    <rect x="605" y="55" width="135" height="70" rx="12" style="fill:var(--accent-soft);stroke:var(--accent);stroke-width:1.5"/>
    <text x="672" y="85" text-anchor="middle" style="fill:var(--text);font:600 16px system-ui">SQLite</text>
    <text x="672" y="106" text-anchor="middle" style="fill:var(--muted);font:12px system-ui">data/app.db</text>
    <line x1="163" y1="90" x2="205" y2="90" marker-end="url(#ah)" style="stroke:var(--accent);stroke-width:2"/>
    <line x1="358" y1="90" x2="400" y2="90" marker-end="url(#ah)" style="stroke:var(--accent);stroke-width:2"/>
    <line x1="553" y1="90" x2="595" y2="90" marker-end="url(#ah)" style="stroke:var(--accent);stroke-width:2"/>
    <text x="380" y="170" text-anchor="middle" style="fill:var(--muted);font:13px system-ui">models/ (Usuario, Livro, Emprestimo) são usados por todas as camadas</text>
  </svg>
</section>

<section>
  <h2>Requisitos</h2>
  <ul>
    <li>Python 3.15 ou superior</li>
    <li><a href="https://python-poetry.org/docs/">Poetry</a> para gerenciamento de dependências e ambiente</li>
  </ul>
</section>

<section>
  <h2>Instalação</h2>
  <p>Clone o repositório e instale as dependências:</p>
<pre><code>git clone https://github.com/vittorguimaraes-git/library-manager-api.git
cd library-manager-api
poetry install</code></pre>
  <p>O banco SQLite fica em <code>data/app.db</code>. Para criar o arquivo e as tabelas, execute:</p>
<pre><code>poetry run python -c "from library_manager.database.db import Database; Database().criar_tabelas()"</code></pre>
  <p>O CLI cria as tabelas automaticamente ao iniciar. O arquivo pode ser aberto em ferramentas como o DB Browser for SQLite.</p>
</section>

<section>
  <h2>Uso</h2>
  <p>Depois de instalar o projeto com <code>poetry install</code>, inicie o CLI com:</p>
<pre><code>poetry run library-manager</code></pre>
  <p>O menu permite:</p>
  <ul>
    <li>Cadastrar usuários e livros.</li>
    <li>Registrar empréstimos e devoluções (datas no formato <code>DD/MM/AAAA</code>).</li>
    <li>Buscar usuários por e-mail, livros por título e empréstimos ativos pelo ID do livro.</li>
    <li>Consultar os registros das tabelas <code>usuarios</code>, <code>livros</code> e <code>emprestimos</code>.</li>
    <li>Sair pelo menu, escolhendo a opção <code>0</code>.</li>
  </ul>
  <p>Entradas que precisam ser números inteiros, como o ano de publicação e o ID do livro, são validadas pelo CLI; se o valor não for numérico, ele informa o erro e retorna ao menu.</p>

  <h3>Uso pelo código Python</h3>
<pre><code>from library_manager import Services

services = Services()
services.criar_banco()
services.cadastrar_usuario("Maria Silva", "maria@example.com")
services.cadastrar_livro("1984", "George Orwell", 1949)
services.registrar_emprestimo("maria@example.com", "1984", "18/12/2026")</code></pre>
  <p><code>cadastrar_usuario()</code> e <code>cadastrar_livro()</code> retornam <code>True</code> após persistir os dados e <code>False</code> se a validação falhar. <code>registrar_emprestimo()</code> retorna <code>True</code> se o empréstimo for registrado e <code>False</code> se os dados forem inválidos, o usuário/livro não existir ou o livro já estiver emprestado. <code>registrar_devolucao(id_livro, data)</code> registra a devolução do empréstimo ativo daquele livro; a data deve estar no formato <code>DD/MM/AAAA</code> e não pode ser anterior à data do empréstimo.</p>
  <p><code>Services</code> aceita uma dependência de banco no construtor (<code>Services(database=...)</code>), permitindo substituir o banco em testes ou em outras configurações.</p>

  <h3>Camada de persistência</h3>
  <p>As operações de persistência estão em <code>library_manager.database.db.Database</code>. Cada instância pode receber um caminho de banco (<code>Database(path)</code>); sem caminho, usa <code>data/app.db</code>.</p>
  <h3>Referência dos métodos</h3>
  <p>Cada método abaixo mostra o nome, os parâmetros e o que devolve. Os parâmetros de data sempre seguem o formato <code>DD/MM/AAAA</code>.</p>

  <p class="group-title"><strong>Classe <code>Services</code></strong> · regras de negócio</p>
  <div class="methods">
    <div class="method"><code class="sig">criar_banco()</code><p>Cria as tabelas do banco, se ainda não existirem.</p></div>
    <div class="method"><code class="sig">cadastrar_usuario(nome, email)</code><ul><li><b>nome</b>: nome do usuário.</li><li><b>email</b>: e-mail do usuário.</li></ul><p class="ret">Retorna <code>True</code> ao gravar, ou <code>False</code> se a validação falhar.</p></div>
    <div class="method"><code class="sig">cadastrar_livro(titulo, autor, ano_publicacao)</code><ul><li><b>titulo</b>: título do livro.</li><li><b>autor</b>: nome do autor.</li><li><b>ano_publicacao</b>: ano em número inteiro.</li></ul><p class="ret">Retorna <code>True</code> ou <code>False</code>.</p></div>
    <div class="method"><code class="sig">registrar_emprestimo(email_usuario, titulo_livro, data)</code><ul><li><b>email_usuario</b>: e-mail de um usuário cadastrado.</li><li><b>titulo_livro</b>: título de um livro cadastrado.</li><li><b>data</b>: data do empréstimo.</li></ul><p class="ret">Retorna <code>True</code> se registrar. Retorna <code>False</code> se algo não for válido, o usuário ou livro não existir, ou o livro já estiver emprestado.</p></div>
    <div class="method"><code class="sig">registrar_devolucao(id_livro, data)</code><ul><li><b>id_livro</b>: ID do livro emprestado.</li><li><b>data</b>: data da devolução, que não pode ser anterior à do empréstimo.</li></ul><p class="ret">Retorna <code>True</code> se houver empréstimo ativo e a data for válida, ou <code>False</code>.</p></div>
  </div>

  <p class="group-title"><strong>Classe <code>Database</code></strong> · operações SQLite</p>
  <div class="methods">
    <div class="method"><code class="sig">inserir_usuario(nome, email)</code><p>Grava um registro na tabela de usuários.</p></div>
    <div class="method"><code class="sig">buscar_usuario(email)</code><p>Procura um usuário pelo e-mail.</p><p class="ret">Retorna um <code>Usuario</code> ou <code>None</code>.</p></div>
    <div class="method"><code class="sig">inserir_livro(titulo, autor, ano_publicacao)</code><p>Grava um registro na tabela de livros.</p></div>
    <div class="method"><code class="sig">buscar_livro(titulo)</code><p>Procura um livro pelo título, sem diferenciar maiúsculas de minúsculas.</p><p class="ret">Retorna um <code>Livro</code> ou <code>None</code>.</p></div>
    <div class="method"><code class="sig">inserir_emprestimo(email_usuario, titulo_livro, data)</code><p>Registra um empréstimo, desde que o usuário e o livro existam, a data seja válida e o livro esteja disponível.</p><p class="ret">Retorna <code>True</code> ou <code>False</code>.</p></div>
    <div class="method"><code class="sig">buscar_emprestimo_ativo(id_livro)</code><p>Procura o empréstimo em aberto de um livro.</p><p class="ret">Retorna um <code>Emprestimo</code> ou <code>None</code>.</p></div>
    <div class="method"><code class="sig">buscar_emprestimo_por_id(id_emprestimo)</code><p>Procura um empréstimo pelo seu ID, ativo ou já devolvido.</p><p class="ret">Retorna um <code>Emprestimo</code> ou <code>None</code>.</p></div>
    <div class="method"><code class="sig">retirar_emprestimo(id_livro, data)</code><p>Registra a devolução do empréstimo ativo do livro.</p><p class="ret">Retorna <code>True</code> em sucesso, ou <code>False</code> se não houver empréstimo ativo ou a data for inválida.</p></div>
  </div>

  <p>Erros do SQLite, como violações de unicidade ou de chave estrangeira, são propagados pelas operações de persistência.</p>
</section>

<section>
  <h2>Testes</h2>
<pre><code>poetry run pytest</code></pre>
  <p>Os testes cobrem o CLI, validações auxiliares, criação de usuários e livros e operações de busca e empréstimo em um banco SQLite temporário. Eles não alteram <code>data/app.db</code>.</p>
</section>

<section>
  <h2>Qualidade e desenvolvimento</h2>
  <ul>
    <li><code>pytest</code> para testes automatizados</li>
    <li><code>isort</code> para organização dos imports</li>
  </ul>
</section>

<section>
  <h2>Próximos passos</h2>
  <ul class="checklist">
    <li>Implementar uma API REST com FastAPI</li>
    <li>Ampliar a cobertura dos testes</li>
    <li>Adicionar Docker e configuração de deploy</li>
  </ul>
</section>

<section>
  <h2>Origem</h2>
  <p>O código inicial veio do repositório <a href="https://github.com/vittorguimaraes-git/academic-projects">academic-projects</a>, atualmente arquivado.</p>
</section>

<section>
  <h2>Autor</h2>
  <p>Vittor Guimarães · <a href="https://www.linkedin.com/in/vittor-guimar%C3%A3es-0b3a0b42a/">LinkedIn</a></p>
</section>

</main>
</body>
</html>
