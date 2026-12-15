import pytest
from library_manager import ServicesUser


@pytest.fixture
def servicer():
    return ServicesUser()

class TestServicesUser:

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
            - Não deve existir campos vazios
            - e-mail deve ser válido
        """

        assert servicer.criar_usuario(nome, email) is None





