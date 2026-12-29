from datetime import datetime

import pytest

from library_manager.utils.utils import processar_data, validar_nome, normalizar_email


class TestUtils:
    @pytest.mark.parametrize("nome", ["test_", "test1", "------"])
    def test_validar_nome_deve_retornar_false_se_o_nome_for_invalido(self, nome):
        """Retorna False para nome com caractere não permitido ou sem letras."""

        assert validar_nome(nome) == False

    @pytest.mark.parametrize("nome", ["Vittor Guimarães", "V. Guimarães"])
    def test_validar_nome_deve_retornar_true_se_o_nome_valido(self, nome):
        """Retorna True para nome com letras e separadores permitidos."""
        assert validar_nome(nome) == True

    def test_processar_data_deve_retorna_none_se_a_data_informada_for_invalida(self):
        """Retorna None quando a entrada não pode ser interpretada como data."""

        assert processar_data("10.12.2026") is None

    def test_processar_data_deve_retornar_uma_data(self):
        """Converte uma data válida DD/MM/AAAA para datetime.date."""

        esperado = datetime.strptime("10/12/2026", "%d/%m/%Y").date()
        result = processar_data("10/12/2026")

        assert result == esperado

    @pytest.mark.parametrize(
        "email, esperado", [
            ("EXEMPLO@gmail.com", "exemplo@gmail.com"),
            ("Exemplo@gmail.com", "exemplo@gmail.com"),
            (" Exemplo@gmail.com ", "exemplo@gmail.com"),
        ]
    )
    def test_normalizar_email_devolve_email_formatado(self, email, esperado):
        assert normalizar_email(email) == esperado