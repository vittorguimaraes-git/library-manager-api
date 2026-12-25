import warnings

import pytest

from library_manager import Services
from library_manager.database.db import Database


@pytest.fixture
def banco_teste(tmp_path):
    """Cria banco temporário para isolar os testes de serviços."""
    database = Database(tmp_path / "test.db")
    database.criar_tabelas()
    return database


@pytest.fixture
def servicer(banco_teste):
    """Cria Services conectado ao banco temporário."""
    return Services(database=banco_teste)


class TestServices:
    @pytest.mark.parametrize(
        "nome, email", [("test", "test@gmail.com"), ("", ""), ("?????", "test@@gmail")]
    )
    def test_cadastrar_usuario_deve_retornar_false_se_alguma_validacao_falhar(
        self, servicer, nome, email, banco_teste
    ):
        """Retorna False para nome curto, campos vazios ou e-mail inválido."""

        assert servicer.cadastrar_usuario(nome, email) is False

    def test_cadastrar_usuario_deve_retornar_true(self, servicer, banco_teste):
        """Retorna True ao cadastrar nome e e-mail válidos."""
        result = servicer.cadastrar_usuario("eduardo", "test_@gmail.com")
        assert result is True

    @pytest.mark.parametrize("operacao", ["cadastrar", "buscar"])
    def test_validacao_de_email_nao_consulta_dns(
        self, servicer, banco_teste, monkeypatch, operacao
    ):
        """Valida o formato do e-mail sem depender de uma consulta DNS."""

        def validar_email_offline(email, *, check_deliverability):
            assert check_deliverability is False
            return True

        monkeypatch.setattr(
            "library_manager.services.services.validate_email",
            validar_email_offline,
        )

        if operacao == "cadastrar":
            resultado = servicer.cadastrar_usuario("eduardo", "test@gmail.com")
            assert resultado is True
        else:
            banco_teste.inserir_usuario("eduardo", "test@gmail.com")
            usuario = servicer.buscar_usuario("test@gmail.com")
            assert usuario.email == "test@gmail.com"

    def test_validacao_invalida_nao_emite_warning(self, servicer):
        """Falhas de validação são retornadas sem emitir warnings."""
        with warnings.catch_warnings(record=True) as emitted:
            warnings.simplefilter("always")
            assert servicer.cadastrar_usuario("", "") is False

        assert emitted == []

    def test_cadastrar_livro_deve_retornar_true(self, servicer, banco_teste):
        """Retorna True ao cadastrar livro com título, autor e ano válidos."""
        result = servicer.cadastrar_livro("1984", "George Orwell", 1949)
        assert result is True

    @pytest.mark.parametrize(
        "titulo,autor,ano",
        [
            ("", "George Orwell", 1949),
            ("1984", "", 1949),
            ("1984", "George Orwell", -1),
            ("1984", "George Orwell", "1949"),
        ],
    )
    def test_cadastrar_livro_deve_retornar_false_se_alguma_validacao_falhar(
        self, servicer, titulo, autor, ano, banco_teste
    ):
        """Retorna False para campos vazios, ano não positivo ou tipo incorreto."""

        assert servicer.cadastrar_livro(titulo, autor, ano) is False

    def test_registrar_emprestimo_deve_retornar_true(self, servicer, banco_teste):
        """Persiste empréstimo quando usuário, livro e data são válidos."""
        servicer.cadastrar_usuario("test da silva", "test@gmail.com")
        servicer.cadastrar_livro("1984", "George Orwell", 1949)

        result = servicer.registrar_emprestimo("test@gmail.com", "1984", "18/12/2026")

        assert result is True

        emprestimos = servicer.database.buscar("emprestimos")
        assert len(emprestimos) == 1

    def test_buscar_emprestimo_ativo_retorna_false_se_id_for_booleano(
        self, servicer
    ):
        """Não aceita True como ID, embora bool seja subtipo de int."""
        servicer.cadastrar_usuario("test da silva", "test@gmail.com")
        servicer.cadastrar_livro("1984", "George Orwell", 1949)
        servicer.registrar_emprestimo("test@gmail.com", "1984", "18/12/2026")

        assert servicer.buscar_emprestimo_ativo(True) is False

    def test_registrar_emprestimo_deve_falhar_se_usuario_nao_existir(
        self, servicer, banco_teste
    ):
        """Retorna False e não persiste se o e-mail não estiver cadastrado."""
        servicer.cadastrar_livro("1984", "George Orwell", 1949)

        result = servicer.registrar_emprestimo(
            "inexistente@gmail.com", "1984", "18/12/2026"
        )

        assert result is False

        assert servicer.database.buscar("emprestimos") == []

    @pytest.mark.parametrize(
        "id_emprestimo, data, esperado",
        [
            (-1, "18/12/2026", False),
            (0, "18/12/2026", False),
            (1, 18/12/2026, False),
            (None, "18/12/2026", False),
            (1, "data_invalida", False),
            (1, '17/12/2026', False)
        ],
    )
    def test_registrar_devolucao_retorna_false_se_alguma_validacao_falhar(
        self, servicer, banco_teste, id_emprestimo, data, esperado
    ):
        """Retorna False para ID inválido ou data inválida/anterior ao empréstimo."""

        servicer.cadastrar_livro("1984", "George Orwell", 1949)
        servicer.cadastrar_usuario("test da silva", "test@gmail.com")
        servicer.registrar_emprestimo("test@gmail.com", "1984", "18/12/2026")

        assert servicer.registrar_devolucao(id_emprestimo, data) == esperado

    def test_registrar_devolucao_retorna_true_caso_tudo_ok(
        self, servicer, banco_teste
    ):
        """Retorna True ao devolver empréstimo com dados válidos."""

        servicer.cadastrar_livro("1984", "George Orwell", 1949)
        servicer.cadastrar_usuario("test da silva", "test@gmail.com")
        servicer.registrar_emprestimo("test@gmail.com", "1984", "17/12/2026")

        assert servicer.registrar_devolucao(1, "18/12/2026") is True
