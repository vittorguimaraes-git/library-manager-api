import pytest
from library_manager import Services, User, Book


@pytest.fixture
def servicer():
    return Services()

class TestServices:
    @pytest.mark.parametrize(
        'nome, email',
        [
            ('test', 'test@gmail.com'),
            ('', ''),
            ('?????', 'test@@gmail')
        ]
    )
    def test_criar_usuario_deve_retornar_none_se_alguma_validacao_falhar(self, servicer, nome, email):
        """
            Regras de validação:

            - Nome deve conter ao menos 5 caracteres
            - Não devem existir campos vazios
            - e-mail deve ser válido
        """

        assert servicer.criar_usuario(nome, email) is None

    def test_criar_usuario_deve_retornar_um_usuario(self, servicer):
        result = servicer.criar_usuario('eduardo', 'test_@gmail.com')
        assert isinstance(result, User)

    @pytest.mark.parametrize(
        "titulo,autor,ano", [
            ("", "George Orwell", 1949),
            ("1984", "", 1949),
            ("1984", "George Orwell", -1),
            ("1984", "George Orwell", "1949")

        ]
    )
    def test_criar_livro_deve_retornar_none_se_alguma_validacao_falhar(self, servicer, titulo, autor,
                                                                       ano):
        """
            Regras de validação:
            - Não devem existir campos vazios
            - Ano não pode ser um número negativo
            - ANo tem que ser um tipo inteiro
        """

        assert servicer.criar_livro(titulo,autor,ano) is None