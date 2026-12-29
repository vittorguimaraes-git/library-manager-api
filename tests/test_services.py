import warnings
from datetime import date, timedelta

import pytest

from library_manager import Services
from library_manager.database.db import Database
from library_manager.exceptions import (AnoInvalido, DataInvalida,
                                        EmailInvalido, EmprestimoInvalido,
                                        EmprestimoNaoEncontrado,
                                        IdInvalido, LivroInvalido,
                                        LivroJaEmprestado, LivroNaoEncontrado,
                                        NomeInvalido, TabelaInvalida,
                                        UsuarioInvalido, UsuarioNaoEncontrado, UsuarioJaCadastrado)
from library_manager.models.models import Usuario
from library_manager.services.services import MAX_ID


def data_relativa(dias):
    """Retorna, em DD/MM/AAAA, a data de hoje somada aos dias informados."""
    return (date.today() + timedelta(days=dias)).strftime("%d/%m/%Y")


# Relativas a hoje: os serviços rejeitam datas futuras.
ANTEONTEM = data_relativa(-2)
ONTEM = data_relativa(-1)
HOJE = data_relativa(0)
AMANHA = data_relativa(1)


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
            ("V", "test@gmail.com", NomeInvalido),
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

    def test_cadastrar_usuario_lanca_excecao_se_usuario_ja_cadastrado(
            self, servicer
    ):
        servicer.cadastrar_usuario("eduardo", "test@gmail.com")

        with pytest.raises(UsuarioJaCadastrado):
            servicer.cadastrar_usuario("eduardo", "test@gmail.com")

    @pytest.mark.parametrize(
        "email", ["TEST@GMAIL.COM", "Test@gmail.com", "test@Gmail.Com"]
    )
    def test_cadastrar_usuario_nao_duplica_conta_se_so_a_capitalizacao_mudar(
        self, servicer, email
    ):
        """Trata e-mails que só diferem em maiúsculas como a mesma conta."""
        servicer.cadastrar_usuario("eduardo", "test@gmail.com")

        with pytest.raises(UsuarioJaCadastrado):
            servicer.cadastrar_usuario("eduardo", email)

        usuarios = servicer.buscar("usuarios")
        assert [usuario.email for usuario in usuarios] == ["test@gmail.com"]

    def test_cadastrar_usuario_nao_duplica_conta_se_a_primeira_tiver_maiusculas(
        self, servicer
    ):
        """Normaliza também o e-mail do primeiro cadastro."""
        servicer.cadastrar_usuario("eduardo", "TEST@Gmail.com")

        with pytest.raises(UsuarioJaCadastrado):
            servicer.cadastrar_usuario("eduardo", "test@gmail.com")

        usuarios = servicer.buscar("usuarios")
        assert [usuario.email for usuario in usuarios] == ["test@gmail.com"]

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
        livro = servicer.buscar_livro("1984")[0]

        result = servicer.registrar_emprestimo(
            "test@gmail.com", livro.id, ONTEM
        )

        assert result is True

        emprestimos = servicer.database.buscar("emprestimos")
        assert len(emprestimos) == 1

    def test_registrar_emprestimo_encontra_usuario_com_outra_capitalizacao(
        self, servicer
    ):
        """Associa o empréstimo à conta certa mesmo com maiúsculas no e-mail."""
        servicer.cadastrar_usuario("outra pessoa", "outra@gmail.com")
        servicer.cadastrar_usuario("test da silva", "test@gmail.com")
        servicer.cadastrar_livro("1984", "George Orwell", 1949)
        usuario = servicer.buscar_usuario("test@gmail.com")
        livro = servicer.buscar_livro("1984")[0]

        result = servicer.registrar_emprestimo(
            "TEST@gmail.com", livro.id, ONTEM
        )

        assert result is True
        emprestimo = servicer.buscar_emprestimo_ativo(livro.id)
        assert emprestimo.id_usuario == usuario.id

    def test_registrar_emprestimo_lanca_erro_se_data_for_futura(self, servicer):
        """Rejeita data posterior a hoje e não persiste o empréstimo."""
        servicer.cadastrar_usuario("test da silva", "test@gmail.com")
        servicer.cadastrar_livro("1984", "George Orwell", 1949)
        livro = servicer.buscar_livro("1984")[0]

        with pytest.raises(DataInvalida):
            servicer.registrar_emprestimo("test@gmail.com", livro.id, AMANHA)

        assert servicer.buscar("emprestimos") == []

    @pytest.mark.parametrize(
        "id_emprestimo",
        [
            True, MAX_ID + 1, 0, -1
        ]
    )
    def test_buscar_emprestimo_ativo_lanca_erro_se_id_for_invalido(self, servicer, id_emprestimo):
        """Rejeita booleanos, IDs não positivos e maiores que MAX_ID."""
        with pytest.raises(IdInvalido):
            servicer.buscar_emprestimo_ativo(id_emprestimo)

    def test_buscar_emprestimo_ativo_retorna_none_com_max_id(self, servicer):
        result = servicer.buscar_emprestimo_ativo(MAX_ID)

        assert result is None

    def test_registrar_emprestimo_lanca_erro_se_usuario_nao_existir(
        self, servicer, banco_teste
    ):
        """Lança erro e não persiste se o e-mail não estiver cadastrado."""
        servicer.cadastrar_livro("1984", "George Orwell", 1949)
        livro = servicer.buscar_livro("1984")[0]

        with pytest.raises(UsuarioNaoEncontrado):
            servicer.registrar_emprestimo(
                "inexistente@gmail.com", livro.id, ONTEM
            )

        assert servicer.database.buscar("emprestimos") == []

    def test_registrar_emprestimo_lanca_erro_se_livro_nao_existir(
        self, servicer
    ):
        servicer.cadastrar_usuario("test da silva", "test@gmail.com")

        with pytest.raises(LivroNaoEncontrado):
            servicer.registrar_emprestimo(
                "test@gmail.com", 999, ONTEM
            )

    def test_registrar_emprestimo_lanca_erro_se_livro_ja_emprestado(
        self, servicer
    ):
        servicer.cadastrar_usuario("test da silva", "test@gmail.com")
        servicer.cadastrar_livro("1984", "George Orwell", 1949)
        livro = servicer.buscar_livro("1984")[0]
        servicer.registrar_emprestimo("test@gmail.com", livro.id, ONTEM)

        with pytest.raises(LivroJaEmprestado):
            servicer.registrar_emprestimo(
                "test@gmail.com", livro.id, HOJE
            )

    def test_registrar_devolucao_lanca_erro_se_nao_ha_emprestimo_ativo(
        self, servicer
    ):
        with pytest.raises(EmprestimoNaoEncontrado):
            servicer.registrar_devolucao(1, ONTEM)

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
            (-1, ONTEM, IdInvalido),
            (0, ONTEM, IdInvalido),
            (1, 18 / 12 / 2026, DataInvalida),
            (None, ONTEM, IdInvalido),
            (1, "data_invalida", DataInvalida),
            (1, ANTEONTEM, DataInvalida),
        ],
    )
    def test_registrar_devolucao_lanca_excecao_se_alguma_validacao_falhar(
        self, servicer, banco_teste, id_emprestimo, data, erro
    ):
        """Lança a exceção específica para ID ou data de devolução inválidos."""

        servicer.cadastrar_livro("1984", "George Orwell", 1949)
        servicer.cadastrar_usuario("test da silva", "test@gmail.com")
        livro = servicer.buscar_livro("1984")[0]
        servicer.registrar_emprestimo("test@gmail.com", livro.id, ONTEM)

        with pytest.raises(erro):
            servicer.registrar_devolucao(id_emprestimo, data)

    def test_registrar_devolucao_retorna_true_caso_tudo_ok(
        self, servicer, banco_teste
    ):
        """Retorna True ao devolver empréstimo com dados válidos."""

        servicer.cadastrar_livro("1984", "George Orwell", 1949)
        servicer.cadastrar_usuario("test da silva", "test@gmail.com")
        livro = servicer.buscar_livro("1984")[0]
        servicer.registrar_emprestimo("test@gmail.com", livro.id, ANTEONTEM)

        assert servicer.registrar_devolucao(1, ONTEM) is True

    def test_cadastrar_usuario_aceita_nome_com_dois_caracteres(self, servicer):
        """Aceita o menor tamanho de nome permitido."""
        assert servicer.cadastrar_usuario("Jo", "jo@gmail.com") is True

    def test_cadastrar_usuario_remove_espacos_externos_do_email(self, servicer):
        """Aceita e-mail com espaços externos e o salva sem eles."""
        servicer.cadastrar_usuario("eduardo", " test@gmail.com ")

        usuarios = servicer.buscar("usuarios")
        assert [usuario.email for usuario in usuarios] == ["test@gmail.com"]

    @pytest.mark.parametrize(
        "nome, email", [(None, "test@gmail.com"), ("eduardo", 123)]
    )
    def test_cadastrar_usuario_lanca_erro_se_dado_nao_for_texto(
        self, servicer, nome, email
    ):
        with pytest.raises(UsuarioInvalido, match="devem ser strings"):
            servicer.cadastrar_usuario(nome, email)

    @pytest.mark.parametrize(
        "titulo, autor, ano, erro",
        [
            (1984, "George Orwell", 1949, LivroInvalido),
            ("1984", None, 1949, LivroInvalido),
            ("1984", "George Orwell", True, AnoInvalido),
            ("1984", "George Orwell", 0, AnoInvalido),
            ("1984", "George Orwell", 10000, AnoInvalido),
        ],
    )
    def test_cadastrar_livro_lanca_erro_para_tipo_ou_ano_fora_do_limite(
        self, servicer, titulo, autor, ano, erro
    ):
        with pytest.raises(erro):
            servicer.cadastrar_livro(titulo, autor, ano)

        assert servicer.buscar("livros") == []

    @pytest.mark.parametrize(
        "email, id_livro, data, erro",
        [
            (None, 1, ONTEM, EmprestimoInvalido),
            ("test@gmail.com", "1", ONTEM, EmprestimoInvalido),
            ("test@gmail.com", 1, None, EmprestimoInvalido),
            ("", 1, ONTEM, EmprestimoInvalido),
            ("test@gmail.com", 1, "", EmprestimoInvalido),
            ("test@gmail.com", True, ONTEM, IdInvalido),
            ("test@gmail.com", 0, ONTEM, IdInvalido),
            ("test@gmail.com", MAX_ID + 1, ONTEM, IdInvalido),
            ("test@@gmail", 1, ONTEM, EmailInvalido),
            ("test@gmail.com", 1, "2026-12-18", DataInvalida),
        ],
    )
    def test_registrar_emprestimo_lanca_excecao_se_alguma_validacao_falhar(
        self, servicer, email, id_livro, data, erro
    ):
        """Rejeita dados inválidos mesmo com usuário e livro cadastrados."""
        servicer.cadastrar_usuario("test da silva", "test@gmail.com")
        servicer.cadastrar_livro("1984", "George Orwell", 1949)

        with pytest.raises(erro):
            servicer.registrar_emprestimo(email, id_livro, data)

        assert servicer.buscar("emprestimos") == []

    def test_cadastrar_livro_aceita_ano_nos_limites(self, servicer):
        """Aceita o menor ano permitido e o ano atual."""
        ano_atual = date.today().year

        servicer.cadastrar_livro("Livro antigo", "Autor", 1)
        servicer.cadastrar_livro("Livro novo", "Autor", ano_atual)

        livros = servicer.buscar("livros")
        assert [livro.ano_publicacao for livro in livros] == [1, ano_atual]

    def test_cadastrar_livro_lanca_erro_se_ano_for_futuro(self, servicer):
        """Rejeita o ano seguinte ao atual e não persiste o livro."""
        with pytest.raises(AnoInvalido):
            servicer.cadastrar_livro(
                "Livro futuro", "Autor", date.today().year + 1
            )

        assert servicer.buscar("livros") == []

    def test_registrar_devolucao_lanca_erro_se_id_exceder_o_limite(
        self, servicer
    ):
        with pytest.raises(IdInvalido):
            servicer.registrar_devolucao(MAX_ID + 1, ONTEM)

    def test_registrar_devolucao_lanca_erro_se_data_for_futura(self, servicer):
        """Rejeita data posterior a hoje e mantém o empréstimo ativo."""
        servicer.cadastrar_usuario("test da silva", "test@gmail.com")
        servicer.cadastrar_livro("1984", "George Orwell", 1949)
        servicer.registrar_emprestimo("test@gmail.com", 1, ONTEM)

        with pytest.raises(DataInvalida):
            servicer.registrar_devolucao(1, AMANHA)

        assert servicer.buscar_emprestimo_ativo(1) is not None

    def test_livro_devolvido_pode_ser_emprestado_novamente(self, servicer):
        servicer.cadastrar_usuario("test da silva", "test@gmail.com")
        servicer.cadastrar_livro("1984", "George Orwell", 1949)
        servicer.registrar_emprestimo("test@gmail.com", 1, ANTEONTEM)
        servicer.registrar_devolucao(1, ONTEM)

        servicer.registrar_emprestimo("test@gmail.com", 1, HOJE)

        emprestimo = servicer.buscar_emprestimo_ativo(1)
        data_salva = date.fromisoformat(emprestimo.emprestado_em)
        assert data_salva.strftime("%d/%m/%Y") == HOJE

    @pytest.mark.parametrize("email", [None, "", "   ", "test@@gmail"])
    def test_buscar_usuario_lanca_erro_se_email_for_invalido(
        self, servicer, email
    ):
        with pytest.raises(EmailInvalido):
            servicer.buscar_usuario(email)

    def test_buscar_usuario_normaliza_o_email(self, servicer):
        """Encontra a conta apesar de maiúsculas e espaços externos."""
        servicer.cadastrar_usuario("eduardo", "test@gmail.com")

        usuario = servicer.buscar_usuario(" TEST@gmail.com ")

        assert usuario.email == "test@gmail.com"

    @pytest.mark.parametrize("titulo", [None, "", "   "])
    def test_buscar_livro_lanca_erro_se_titulo_for_invalido(
        self, servicer, titulo
    ):
        with pytest.raises(LivroInvalido):
            servicer.buscar_livro(titulo)

    def test_buscar_lanca_erro_se_tabela_nao_for_texto(self, servicer):
        with pytest.raises(TabelaInvalida):
            servicer.buscar(None)
