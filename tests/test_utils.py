from datetime import datetime

import pytest

from library_manager.utils.utils import processar_data, validar_nome


class TestUtils:
    @pytest.mark.parametrize("nome", ["test_", "test1"])
    def test_validar_nome_deve_retornar_false_se_o_nome_for_invalido(self, nome):
        """Retorna False para nome com caractere especial ou número."""

        assert validar_nome(nome) == False

    def test_validar_nome_deve_retornar_true_se_o_nome_valido(self):
        """Retorna True para nome sem caracteres proibidos."""
        assert validar_nome("Vittor Guimarães") == True

    def test_processar_data_deve_retorna_none_se_a_data_informada_for_invalida(self):
        """Retorna None quando a data não segue o formato DD/MM/AAAA."""

        assert processar_data("10.12.2026") is None

    def test_processar_data_deve_retornar_uma_data(self):
        """Converte data DD/MM/AAAA para datetime.date."""

        esperado = datetime.strptime("10/12/2026", "%d/%m/%Y").date()
        result = processar_data("10/12/2026")

        assert result == esperado
