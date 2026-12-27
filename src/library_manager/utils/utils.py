from datetime import datetime


def validar_nome(nome: str) -> bool:
    """Verifica se o nome contém apenas letras e separadores permitidos."""
    if any(letra.isdigit() for letra in nome.strip()):
        return False

    return all(
        letra.isalpha() or letra in " -'’"
        for letra in nome
    )

def processar_data(data: str):
    """Converte uma data DD/MM/AAAA para date ou retorna None se inválida."""
    try:
        return datetime.strptime(data.strip(), "%d/%m/%Y").date()
    except ValueError:
        return None
