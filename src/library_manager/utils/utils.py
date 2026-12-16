from datetime import datetime

def validar_nome(nome):
    """
        Verifica se a string passada é um nome válido
    """
    if '-' in nome.strip() or '_' in nome.strip():
        return False

    elif any(letra.isdigit() for letra in nome.strip()):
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

