from datetime import datetime
import re
from warnings import warn

def validar_nome(nome: str) -> bool:
    """
        Verifica se a string passada é um nome válido
    """
    especial =  re.findall(r"[^a-zA-Z0-9\s]", nome.strip())

    if especial:
        warn('O nome não deve conter caracteres especias')
        return False

    elif any(letra.isdigit() for letra in nome.strip()):
        warn('O nome não deve conter números')
        return False

    return True


def processar_data(data: str):
    """
        Transforma uma string passada em um objeto datetime.date
    """
    try:
        return datetime.strptime(data.strip(), '%d/%m/%Y').date()
    except ValueError:
        return None