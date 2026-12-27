import warnings

import pytest

from library_manager import Services
from library_manager.database.db import Database
from library_manager.exceptions import (AnoInvalido, DataInvalida,
                                        EmailInvalido, EmprestimoNaoEncontrado,
                                        IdInvalido, LivroInvalido,
                                        LivroJaEmprestado, LivroNaoEncontrado,
                                        NomeInvalido, TabelaInvalida,
                                        UsuarioInvalido, UsuarioNaoEncontrado)
from library_manager.models.models import Usuario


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
        "nome, email, erro",
        [
            ("test", "test@gmail.com", NomeInvalido),
            ("", "", UsuarioInvalido),
            ("?????", "test@@gmail", EmailInvalido),
            ("?????", "test@gmail.com", NomeInvalido),
        ],
    )
    def test_cadastrar_usuario_lanca_excecao_se_alguma_validacao_falhar(
        self, servicer, nome, email, erro
    ):
        """Lança a exceção específica para dados de usuário inválidos."""

        with pytest.raises(erro):
            servicer.cadastrar_usuario(nome, email)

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
        """Falhas de validação são lançadas sem emitir warnings."""
        with warnings.catch_warnings(record=True) as emitted:
            warnings.simplefilter("always")
            with pytest.raises(UsuarioInvalido):
                servicer.cadastrar_usuario("", "")

        assert emitted == []

    def test_cadastrar_livro_deve_retornar_true(self, servicer, banco_teste):
        """Retorna True ao cadastrar livro com título, autor e ano válidos."""
        result = servicer.cadastrar_livro("1984", "George Orwell", 1949)
        assert result is True

    @pytest.mark.parametrize(
        "titulo,autor,ano,erro",
        [
            ("", "George Orwell", 1949, LivroInvalido),
            ("1984", "", 1949, LivroInvalido),
            ("1984", "George Orwell", -1, AnoInvalido),
            ("1984", "George Orwell", "1949", AnoInvalido),
        ],
    )
    def test_cadastrar_livro_lanca_excecao_se_alguma_validacao_falhar(
        self, servicer, titulo, autor, ano, erro
    ):
        """Lança a exceção específica para dados de livro inválidos."""

        with pytest.raises(erro):
            servicer.cadastrar_livro(titulo, autor, ano)

    def test_registrar_emprestimo_deve_retornar_true(self, servicer, banco_teste):
        """Persiste empréstimo quando usuário, livro e data são válidos."""
        servicer.cadastrar_usuario("test da silva", "test@gmail.com")
        servicer.cadastrar_livro("1984", "George Orwell", 1949)

        result = servicer.registrar_emprestimo("test@gmail.com", "1984", "18/12/2026")

        assert result is True

        emprestimos = servicer.database.buscar("emprestimos")
        assert len(emprestimos) == 1

    def test_buscar_emprestimo_ativo_lanca_erro_se_id_for_booleano(self, servicer):
        """Não aceita True como ID, embora bool seja subtipo de int."""
        with pytest.raises(IdInvalido):
            servicer.buscar_emprestimo_ativo(True)

    def test_registrar_emprestimo_lanca_erro_se_usuario_nao_existir(
        self, servicer, banco_teste
    ):
        """Lança erro e não persiste se o e-mail não estiver cadastrado."""
        servicer.cadastrar_livro("1984", "George Orwell", 1949)

        with pytest.raises(UsuarioNaoEncontrado):
            servicer.registrar_emprestimo(
                "inexistente@gmail.com", "1984", "18/12/2026"
            )

        assert servicer.database.buscar("emprestimos") == []

    def test_registrar_emprestimo_lanca_erro_se_livro_nao_existir(
        self, servicer
    ):
        servicer.cadastrar_usuario("test da silva", "test@gmail.com")

        with pytest.raises(LivroNaoEncontrado):
            servicer.registrar_emprestimo(
                "test@gmail.com", "livro inexistente", "18/12/2026"
            )

    def test_registrar_emprestimo_lanca_erro_se_livro_ja_emprestado(
        self, servicer
    ):
        servicer.cadastrar_usuario("test da silva", "test@gmail.com")
        servicer.cadastrar_livro("1984", "George Orwell", 1949)
        servicer.registrar_emprestimo("test@gmail.com", "1984", "18/12/2026")

        with pytest.raises(LivroJaEmprestado):
            servicer.registrar_emprestimo(
                "test@gmail.com", "1984", "19/12/2026"
            )

    def test_registrar_devolucao_lanca_erro_se_nao_ha_emprestimo_ativo(
        self, servicer
    ):
        with pytest.raises(EmprestimoNaoEncontrado):
            servicer.registrar_devolucao(1, "18/12/2026")

    def test_buscar_retorna_erro_se_tabela_for_invalida(self, servicer):
        with pytest.raises(TabelaInvalida):
            servicer.buscar("tabela_inexistente")

    def test_buscar_retorna_registros_sem_imprimir(self, servicer, capsys):
        servicer.cadastrar_usuario("Maria Silva", "maria@example.com")

        dados = servicer.buscar("usuarios")

        assert len(dados) == 1
        assert isinstance(dados[0], Usuario)
        assert dados[0].id == 1
        assert dados[0].nome == "Maria Silva"
        assert dados[0].email == "maria@example.com"
        assert capsys.readouterr().out == ""

    @pytest.mark.parametrize(
        "id_emprestimo, data, erro",
        [
            (-1, "18/12/2026", IdInvalido),
            (0, "18/12/2026", IdInvalido),
            (1, 18 / 12 / 2026, DataInvalida),
            (None, "18/12/2026", IdInvalido),
            (1, "data_invalida", DataInvalida),
            (1, "17/12/2026", DataInvalida),
        ],
    )
    def test_registrar_devolucao_lanca_excecao_se_alguma_validacao_falhar(
        self, servicer, banco_teste, id_emprestimo, data, erro
    ):
        """Lança a exceção específica para ID ou data de devolução inválidos."""

        servicer.cadastrar_livro("1984", "George Orwell", 1949)
        servicer.cadastrar_usuario("test da silva", "test@gmail.com")
        servicer.registrar_emprestimo("test@gmail.com", "1984", "18/12/2026")

        with pytest.raises(erro):
            servicer.registrar_devolucao(id_emprestimo, data)

    def test_registrar_devolucao_retorna_true_caso_tudo_ok(
        self, servicer, banco_teste
    ):
        """Retorna True ao devolver empréstimo com dados válidos."""

        servicer.cadastrar_livro("1984", "George Orwell", 1949)
        servicer.cadastrar_usuario("test da silva", "test@gmail.com")
        servicer.registrar_emprestimo("test@gmail.com", "1984", "17/12/2026")

        assert servicer.registrar_devolucao(1, "18/12/2026") is True
