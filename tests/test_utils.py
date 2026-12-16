from datetime import datetime
import pytest
from library_manager.utils.utils import validar_nome, processar_data

class TestUtils:


    @pytest.mark.parametrize("nome", ['test_', 'test1'])
    def test_validar_nome_deve_retornar_false_se_o_nome_for_invalido(self, nome):
        """
            Regras de válidação:

            - Retorna False se o nome contiver _ ou -
            - Retorna False se houver algum número no nome
        """

        assert validar_nome(nome) == False


    def test_validar_nome_deve_retornar_true_se_o_nome_valido(self):
        assert validar_nome('eduardo') == True


    def test_processar_data_deve_retorna_none_se_a_data_informada_for_invalida(self):

        """
            Regras de válidação:

            - Retorna None se o formato da data for inválido
        """

        assert processar_data("10.12.2026") is None


    def test_processar_data_deve_retornar_uma_data(self):

        esperado = datetime.strptime('10/12/2026', '%d/%m/%Y').date()
        result = processar_data("10/12/2026")

        assert result == esperado

