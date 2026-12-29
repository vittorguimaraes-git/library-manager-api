from datetime import datetime


def validar_nome(nome: str) -> bool:
    """Aceita nomes com letras e separadores permitidos, exigindo ao menos uma letra.

    Espaços externos são ignorados; espaços, pontos, hífens e apóstrofos são
    aceitos como separadores. Números e outros caracteres são rejeitados.
    """
    nome = nome.strip()

    if any(letra.isdigit() for letra in nome):
        return False

    if not any(letra.isalpha() for letra in nome):
        return False

    return all(
        letra.isalpha() or letra in " .-'’"
        for letra in nome
    )

def processar_data(data: str):
    """Converte DD/MM/AAAA em datetime.date, ou retorna None se inválida.

    Espaços antes e depois do valor são ignorados.
    """
    try:
        return datetime.strptime(data.strip(), "%d/%m/%Y").date()
    except ValueError:
        return None

def normalizar_email(email: str) -> str:
    """Remove espaços externos e converte o e-mail para minúsculas."""

    return email.strip().lower()
