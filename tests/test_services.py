import pytest
from library_manager import Services
from library_manager.database.db import Database


@pytest.fixture
def banco_teste(tmp_path):
    database = Database(tmp_path / "test.db")
    database.criar_tabelas()
    return database

@pytest.fixture
def servicer(banco_teste):
    return Services(database=banco_teste)

class TestServices:
    @pytest.mark.parametrize(
        'nome, email',
        [
            ('test', 'test@gmail.com'),
            ('', ''),
            ('?????', 'test@@gmail')
        ]
    )
    def test_cadastrar_usuario_deve_retornar_false_se_alguma_validacao_falhar(
        self, servicer, nome, email, banco_teste
    ):
        """
            Regras de validação:

            - Nome deve conter ao menos 5 caracteres
            - Não devem existir campos vazios
            - e-mail deve ser válido
        """

        assert servicer.cadastrar_usuario(nome, email) is False

    def test_cadastrar_usuario_deve_retornar_true(self, servicer, banco_teste):
        result = servicer.cadastrar_usuario('eduardo', 'test_@gmail.com')
        assert result is True



    def test_cadastrar_livro_deve_retornar_true(self, servicer, banco_teste):
        result = servicer.cadastrar_livro('1984', "George Orwell", 1949)
        assert result is True

    @pytest.mark.parametrize(
        "titulo,autor,ano", [
            ("", "George Orwell", 1949),
            ("1984", "", 1949),
            ("1984", "George Orwell", -1),
            ("1984", "George Orwell", "1949")

        ]
    )
    def test_cadastrar_livro_deve_retornar_false_se_alguma_validacao_falhar(
        self, servicer, titulo, autor, ano, banco_teste
    ):
        """
            Regras de validação:
            - Não devem existir campos vazios
            - Ano não pode ser um número negativo
            - ANo tem que ser um tipo inteiro
        """

        assert servicer.cadastrar_livro(titulo,autor,ano) is False

    def test_registrar_emprestimo_deve_retornar_true(self, servicer, banco_teste):
        servicer.cadastrar_usuario('test da silva', 'test@gmail.com')
        servicer.cadastrar_livro('1984', "George Orwell", 1949)

        result = servicer.registrar_emprestimo('test@gmail.com', '1984', '18/12/2026')

        assert result is True

        emprestimos = servicer.database.buscar('emprestimos')
        assert len(emprestimos) == 1

    def test_registrar_emprestimo_deve_falhar_se_usuario_nao_existir(
        self, servicer, banco_teste
    ):
        servicer.cadastrar_livro('1984', "George Orwell", 1949)

        result = servicer.registrar_emprestimo(
            'inexistente@gmail.com', '1984', '18/12/2026'
        )

        assert result is False

        assert servicer.database.buscar('emprestimos') == []
