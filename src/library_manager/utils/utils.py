import re
from datetime import datetime
from warnings import warn


def validar_nome(nome: str) -> bool:
    """
    Verifica se a string passada é um nome válido
    """
    especial = re.findall(r"[^a-zA-Z0-9\s]", nome.strip())

    if especial:
        warn("O nome não deve conter caracteres especias")
        return False

    elif any(letra.isdigit() for letra in nome.strip()):
        warn("O nome não deve conter números")
        return False

    return True


def processar_data(data: str):
    """
    Transforma uma string passada em um objeto datetime.date
    """
    try:
        return datetime.strptime(data.strip(), "%d/%m/%Y").date()
    except ValueError:
        return None


def criar_menu():
    """Exibe as opções do CLI, lê a escolha e retorna seu número."""
    print("\n1. Cadastrar usuário\n"
          "2. Cadastrar livro\n"
          "3. Registrar empréstimo\n"
          "4. Registrar devolução\n"
          "5. Sair")

    opcao = int(input("Escolha uma opção: "))
    print()
    return opcao