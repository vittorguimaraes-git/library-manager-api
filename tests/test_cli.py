import pytest

from library_manager.cli import main
from library_manager.models.models import Loan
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

        def buscar_emprestimo_ativo(self, id_livro: object) -> Loan:
            return Loan(7, 2, 3, "2026-12-20")

    entradas = iter(["7", "3", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(entradas))

    main(FakeServices())

    saida = capsys.readouterr().out
    assert "ID: 7" in saida
    assert "ID do usuário: 2" in saida
    assert "ID do livro: 3" in saida
    assert "Emprestado em: 2026-12-20" in saida
    assert "Devolvido em: Não devolvido" in saida
