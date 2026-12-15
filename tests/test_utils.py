import pytest
from library_manager.utils.utils import validar_nome

class TestUtils:


    @pytest.mark.parametrize("nome", ['test_', 'test1'])
    def test_validar_nome_deve_retornar_false_se_o_nome_for_invalido(self, nome):
        """
            Regras de válidação:

            - Retorna False se o nome contiver _ ou -
            - Retorna False se houver algum numero no nome
        """

        assert validar_nome(nome) == False


