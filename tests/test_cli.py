import pytest

from library_manager.cli import main
from library_manager.database.db import Database
from library_manager.exceptions import (
    EmailInvalido,
    ErroGerenciadorBiblioteca,
    IdInvalido,
    TabelaInvalida,
)
from library_manager.models.models import Emprestimo, Livro, Usuario
from library_manager.services.services import Services


@pytest.mark.parametrize(
    "resultado, mensagem",
    [
        (True, "Usuário cadastrado com sucesso."),
        (False, "Não foi possível cadastrar o usuário; confira os dados."),
    ],
)
def test_cli_exibe_resultado_ao_cadastrar_usuario(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    resultado: bool,
    mensagem: str,
) -> None:
    class FakeServices(Services):
        def __init__(self) -> None:
            self.resultado = resultado
            self.usuario_cadastrado: tuple[object, object] | None = None
            self.banco_criado = False

        def criar_banco(self) -> bool:
            self.banco_criado = True
            return True

        def cadastrar_usuario(self, nome: object, email: object) -> bool:
            self.usuario_cadastrado = (nome, email)
            return self.resultado

    entradas = iter(["1", "Maria Silva", "maria@example.com", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(entradas))

    services = FakeServices()
    main(services)

    assert mensagem in capsys.readouterr().out
    assert services.banco_criado is True
    assert services.usuario_cadastrado == ("Maria Silva", "maria@example.com")


def test_cli_exibe_excecao_de_dominio_ao_cadastrar_usuario(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    class FakeServices(Services):
        def __init__(self) -> None:
            pass

        def criar_banco(self) -> bool:
            return True

        def cadastrar_usuario(self, nome: object, email: object) -> bool:
            raise EmailInvalido("O e-mail informado é inválido.")

    entradas = iter(["1", "Maria Silva", "email-invalido", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(entradas))

    main(FakeServices())

    assert (
        "Erro [EmailInvalido]: O e-mail informado é inválido."
        in capsys.readouterr().out
    )


def test_cli_exibe_mensagem_quando_usuario_ja_cadastrado(
    tmp_path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    services = Services(database=Database(tmp_path / "cli-duplicado.db"))
    entradas = iter(
        [
            "1", "Eduardo Silva", "eduardo@example.com",
            "1", "Eduardo Silva", "eduardo@example.com",
            "0",
        ]
    )
    monkeypatch.setattr("builtins.input", lambda _: next(entradas))

    main(services)

    assert (
        "Erro [UsuarioJaCadastrado]: "
        "Já existe um usuário cadastrado com esse e-mail."
        in capsys.readouterr().out
    )


def test_cli_mantem_menu_ativo_quando_opcao_nao_e_numero(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    class FakeServices(Services):
        def __init__(self) -> None:
            pass

        def criar_banco(self) -> bool:
            return True

    entradas = iter(["abc", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(entradas))

    main(FakeServices())

    assert "Digite o número de uma opção válida." in capsys.readouterr().out


def test_cli_exibe_falha_ao_inicializar_banco(
    capsys: pytest.CaptureFixture[str],
) -> None:
    class FakeServices(Services):
        def criar_banco(self) -> bool:
            raise ErroGerenciadorBiblioteca("Falha ao acessar o banco de dados.")

    main(FakeServices())

    assert (
        "Erro ao inicializar o banco "
        "[ErroGerenciadorBiblioteca]: Falha ao acessar o banco de dados."
        in capsys.readouterr().out
    )


@pytest.mark.parametrize("encerrar", [EOFError, KeyboardInterrupt])
def test_cli_encerra_sem_traceback_quando_entrada_interrompida(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    encerrar: type[EOFError | KeyboardInterrupt],
) -> None:
    class FakeServices(Services):
        def criar_banco(self) -> bool:
            return True

    def interromper_input(_: str) -> str:
        raise encerrar

    monkeypatch.setattr("builtins.input", interromper_input)

    main(FakeServices())

    assert "Encerrando o Library Manager." in capsys.readouterr().out


def test_cli_rejeita_id_nao_numerico_ao_registrar_emprestimo(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    class FakeServices(Services):
        def __init__(self) -> None:
            self.registro_chamado = False

        def criar_banco(self) -> bool:
            return True

        def registrar_emprestimo(
            self, email_usuario: object, id_livro: object, data: object
        ) -> bool:
            self.registro_chamado = True
            return True

    entradas = iter(["3", "maria@example.com", "id-invalido", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(entradas))
    services = FakeServices()

    main(services)

    assert "O ID deve ser um número inteiro." in capsys.readouterr().out
    assert services.registro_chamado is False


def test_cli_rejeita_ano_nao_numerico_sem_encerrar(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    class FakeServices(Services):
        def __init__(self) -> None:
            self.livro_cadastrado = False

        def criar_banco(self) -> bool:
            return True

        def cadastrar_livro(
            self, titulo: object, autor: object, ano: object
        ) -> bool:
            self.livro_cadastrado = True
            return True

    entradas = iter(["2", "1984", "George Orwell", "inválido", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(entradas))
    services = FakeServices()

    main(services)

    assert "Ano precisa ser um número inteiro." in capsys.readouterr().out
    assert services.livro_cadastrado is False


def test_cli_exibe_dados_do_emprestimo_ativo(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    class FakeServices(Services):
        def __init__(self) -> None:
            pass

        def criar_banco(self) -> bool:
            return True

        def buscar_emprestimo_ativo(self, id_livro: object) -> Emprestimo:
            return Emprestimo(7, 2, 3, "2026-12-20")

    entradas = iter(["7", "3", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(entradas))

    main(FakeServices())

    saida = capsys.readouterr().out
    assert "ID: 7" in saida
    assert "ID do usuário: 2" in saida
    assert "ID do livro: 3" in saida
    assert "Emprestado em: 2026-12-20" in saida
    assert "Devolvido em: Não devolvido" in saida


@pytest.mark.parametrize(
    "resultado, mensagem",
    [
        (True, "Empréstimo registrado com sucesso."),
        (False, "Não foi possível registrar o empréstimo; confira os dados."),
    ],
)
def test_cli_exibe_resultado_ao_registrar_emprestimo(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    resultado: bool,
    mensagem: str,
) -> None:
    class FakeServices(Services):
        def __init__(self) -> None:
            self.emprestimo_registrado: tuple[object, object, object] | None = None

        def criar_banco(self) -> bool:
            return True

        def registrar_emprestimo(
            self, email_usuario: object, id_livro: object, data: object
        ) -> bool:
            self.emprestimo_registrado = (email_usuario, id_livro, data)
            return resultado

    entradas = iter(["3", "maria@example.com", "1", "18/12/2026", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(entradas))
    services = FakeServices()

    main(services)

    assert mensagem in capsys.readouterr().out
    assert services.emprestimo_registrado == (
        "maria@example.com",
        1,
        "18/12/2026",
    )


@pytest.mark.parametrize(
    "resultado, mensagem",
    [
        (True, "Devolução registrada com sucesso."),
        (False, "Não foi possível registrar a devolução; confira os dados."),
    ],
)
def test_cli_exibe_resultado_ao_registrar_devolucao(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    resultado: bool,
    mensagem: str,
) -> None:
    class FakeServices(Services):
        def __init__(self) -> None:
            self.devolucao_registrada: tuple[object, object] | None = None

        def criar_banco(self) -> bool:
            return True

        def registrar_devolucao(
            self, id_livro: object, data_devolucao: object
        ) -> bool:
            self.devolucao_registrada = (id_livro, data_devolucao)
            return resultado

    entradas = iter(["4", "12", "19/12/2026", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(entradas))
    services = FakeServices()

    main(services)

    assert mensagem in capsys.readouterr().out
    assert services.devolucao_registrada == (12, "19/12/2026")


def test_cli_nao_tenta_devolver_quando_id_nao_e_inteiro(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    class FakeServices(Services):
        def __init__(self) -> None:
            self.devolucao_chamada = False

        def criar_banco(self) -> bool:
            return True

        def registrar_devolucao(
            self, id_livro: object, data_devolucao: object
        ) -> bool:
            self.devolucao_chamada = True
            return True

    entradas = iter(["4", "doze", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(entradas))
    services = FakeServices()

    main(services)

    assert "O ID deve ser um número inteiro." in capsys.readouterr().out
    assert services.devolucao_chamada is False


@pytest.mark.parametrize(
    "opcao, entrada, resultado, mensagem",
    [
        (5, "missing@example.com", None, "Não foi possível encontrar o usuário"),
        (6, "Missing book", [], "Não foi possível encontrar o livro"),
    ],
)
def test_cli_informa_quando_busca_nao_encontra_registro(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    opcao: int,
    entrada: str,
    resultado: None | list[Livro],
    mensagem: str,
) -> None:
    class FakeServices(Services):
        def __init__(self) -> None:
            pass

        def criar_banco(self) -> bool:
            return True

        def buscar_usuario(self, email: object) -> object:
            return resultado

        def buscar_livro(self, titulo: object) -> object:
            return resultado

    entradas = iter([str(opcao), entrada, "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(entradas))

    main(FakeServices())

    assert mensagem in capsys.readouterr().out


@pytest.mark.parametrize(
    "opcao, entrada, resultado, mensagem",
    [
        (5, "maria@example.com", Usuario(1, "Maria Silva", "maria@example.com"),
         "Nome: Maria Silva"),
        (6, "1984", [Livro(2, "1984", "George Orwell", 1949)], "George Orwell"),
    ],
)
def test_cli_exibe_registro_encontrado(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    opcao: int,
    entrada: str,
    resultado: Usuario | list[Livro],
    mensagem: str,
) -> None:
    class FakeServices(Services):
        def __init__(self) -> None:
            pass

        def criar_banco(self) -> bool:
            return True

        def buscar_usuario(self, email: object) -> object:
            return resultado

        def buscar_livro(self, titulo: object) -> object:
            return resultado

    entradas = iter([str(opcao), entrada, "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(entradas))

    main(FakeServices())

    assert mensagem in capsys.readouterr().out


def test_cli_normaliza_nome_da_tabela_antes_de_consultar(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class FakeServices(Services):
        def __init__(self) -> None:
            self.tabela_consultada: object | None = None

        def criar_banco(self) -> bool:
            return True

        def buscar(
            self, tabela: object
        ) -> list[Usuario] | list[Livro] | list[Emprestimo]:
            self.tabela_consultada = tabela
            return []

    entradas = iter(["8", " LIVROS ", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(entradas))
    services = FakeServices()

    main(services)

    assert services.tabela_consultada == "livros"


def test_cli_exibe_registros_de_tabela_retornados_pelos_servicos(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    class FakeServices(Services):
        def __init__(self) -> None:
            pass

        def criar_banco(self) -> bool:
            return True

        def buscar(
            self, tabela: object
        ) -> list[Usuario] | list[Livro] | list[Emprestimo]:
            return [Usuario(1, "Maria Silva", "maria@example.com")]

    entradas = iter(["8", "usuarios", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(entradas))

    main(FakeServices())

    assert "Nome: Maria Silva, E-mail: maria@example.com" in capsys.readouterr().out


def test_cli_cadastra_livro_com_dados_validos(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    class FakeServices(Services):
        def __init__(self) -> None:
            self.livro_cadastrado: tuple[object, object, object] | None = None

        def criar_banco(self) -> bool:
            return True

        def cadastrar_livro(
            self, titulo: object, autor: object, ano: object
        ) -> bool:
            self.livro_cadastrado = (titulo, autor, ano)
            return True

    entradas = iter(["2", "1984", "George Orwell", "1949", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(entradas))
    services = FakeServices()

    main(services)

    assert "Livro cadastrado com sucesso." in capsys.readouterr().out
    assert services.livro_cadastrado == ("1984", "George Orwell", 1949)


def test_cli_informa_quando_nao_existe_emprestimo_ativo(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    class FakeServices(Services):
        def __init__(self) -> None:
            self.id_livro_consultado: object | None = None

        def criar_banco(self) -> bool:
            return True

        def buscar_emprestimo_ativo(self, id_livro: object) -> None:
            self.id_livro_consultado = id_livro

    entradas = iter(["7", "14", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(entradas))
    services = FakeServices()

    main(services)

    assert "Não foi possível encontrar um empréstimo ativo" in capsys.readouterr().out
    assert services.id_livro_consultado == 14


@pytest.mark.parametrize("id_livro", ["0", "-3"])
def test_cli_exibe_erro_de_id_invalido_na_busca_de_emprestimo(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    id_livro: str,
) -> None:
    class FakeServices(Services):
        def __init__(self) -> None:
            self.busca_chamada = False

        def criar_banco(self) -> bool:
            return True

        def buscar_emprestimo_ativo(self, id_livro: object) -> None:
            self.busca_chamada = True
            raise IdInvalido("O ID do livro deve ser um inteiro positivo.")

    entradas = iter(["7", id_livro, "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(entradas))
    services = FakeServices()

    main(services)

    assert (
        "Erro [IdInvalido]: O ID do livro deve ser um inteiro positivo."
        in capsys.readouterr().out
    )
    assert services.busca_chamada is True


def test_cli_informa_opcao_fora_do_intervalo(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    class FakeServices(Services):
        def __init__(self) -> None:
            pass

        def criar_banco(self) -> bool:
            return True

    entradas = iter(["9", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(entradas))

    main(FakeServices())

    assert "Escolha uma opção entre 0 e 8." in capsys.readouterr().out


def test_cli_informa_quando_a_tabela_nao_e_reconhecida(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    class FakeServices(Services):
        def __init__(self) -> None:
            self.tabela_consultada: object | None = None

        def criar_banco(self) -> bool:
            return True

        def buscar(
            self, tabela: object
        ) -> list[Usuario] | list[Livro] | list[Emprestimo]:
            self.tabela_consultada = tabela
            raise TabelaInvalida("A tabela informada não é permitida.")

    entradas = iter(["8", "desconhecida", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(entradas))
    services = FakeServices()

    main(services)

    assert (
        "Erro [TabelaInvalida]: A tabela informada não é permitida."
        in capsys.readouterr().out
    )
    assert services.tabela_consultada == "desconhecida"


def test_cli_informa_quando_tabela_nao_tem_registros(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    class EmptyDatabase(Database):
        def __init__(self) -> None:
            pass

        def criar_tabelas(self) -> None:
            pass

        def buscar(self, nome_tabela: str) -> list:
            return []

    entradas = iter(["8", "livros", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(entradas))
    services = Services(database=EmptyDatabase())

    main(services)

    assert "Nenhum registro encontrado." in capsys.readouterr().out


def test_cli_rejeita_id_nao_numerico_na_busca_de_emprestimo(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    class FakeServices(Services):
        def __init__(self) -> None:
            self.busca_chamada = False

        def criar_banco(self) -> bool:
            return True

        def buscar_emprestimo_ativo(self, id_livro: object) -> None:
            self.busca_chamada = True

    entradas = iter(["7", "doze", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(entradas))
    services = FakeServices()

    main(services)

    assert "O ID deve ser um número inteiro." in capsys.readouterr().out
    assert services.busca_chamada is False


@pytest.mark.parametrize("encerrar", [EOFError, KeyboardInterrupt])
def test_cli_encerra_sem_traceback_quando_interrompida_durante_uma_opcao(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    encerrar: type[EOFError | KeyboardInterrupt],
) -> None:
    class FakeServices(Services):
        def criar_banco(self) -> bool:
            return True

    entradas = iter(["1"])

    def interromper_apos_menu(_: str) -> str:
        for entrada in entradas:
            return entrada
        raise encerrar

    monkeypatch.setattr("builtins.input", interromper_apos_menu)

    main(FakeServices())

    assert "Encerrando o Library Manager." in capsys.readouterr().out
