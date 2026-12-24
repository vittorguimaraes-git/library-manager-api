import re
from datetime import datetime

from library_manager.models.models import Book, Loan, User


def validar_nome(nome: str) -> bool:
    """Retorna se o nome contém apenas letras e espaços, sem números."""
    especial = re.findall(r"[^a-zA-Z0-9\s]", nome.strip())

    if especial:
        return False

    elif any(letra.isdigit() for letra in nome.strip()):
        return False

    return True


def processar_data(data: str):
    """Converte uma data DD/MM/AAAA para date ou retorna None se inválida."""
    try:
        return datetime.strptime(data.strip(), "%d/%m/%Y").date()
    except ValueError:
        return None


def criar_menu() -> int:
    """Exibe as opções do CLI, lê a escolha e retorna seu número."""
    print("\n1. Cadastrar usuário\n"
          "2. Cadastrar livro\n"
          "3. Registrar empréstimo\n"
          "4. Registrar devolução\n"
          "5. Buscar usuário\n"
          "6. Buscar livro\n"
          "7. Buscar empréstimos ativo\n"
          "8. Buscar dados da tabela\n"
          "0. Sair\n")

    opcao = int(input("Escolha uma opção: "))
    print()
    return opcao


def mostrar_dados(obj: object) -> None:
    """Exibe os campos principais de um usuário, livro ou empréstimo."""
    if isinstance(obj, User):
        print(f"ID: {obj.id}, Nome: {obj.user}, E-mail: {obj.email}")
    elif isinstance(obj, Book):
        print(
            f"ID: {obj.id}, "
            f"Título: {obj.title}, "
            f"Autor: {obj.author}, "
            f"Ano de publicação: {obj.publication_year}"
        )
    elif isinstance(obj, Loan):
        print(
            f"ID: {obj.id}, "
            f"ID do usuário: {obj.user_id}, "
            f"ID do livro: {obj.book_id}, "
            f"Emprestado em: {obj.borrowed_at}, "
            f"Devolvido em: {obj.returned_at or 'Não devolvido'}"
        )


def mostrar_tabela(db, tabela: str) -> bool:
    """Imprime as linhas da tabela permitida e indica se ela foi reconhecida."""
    if tabela not in {"usuarios", "livros", "emprestimos"}:
        return False

    dados = db.buscar(tabela)
    if not dados:
        print("Nenhum registro encontrado.")
        return True

    match tabela:
        case "usuarios":
            for dado in dados:
                print(f"\nID: {dado[0]}, Nome: {dado[1]}, E-mail: {dado[2]}")
            return True
        case "livros":
            for dado in dados:
                print(
                    f"\nID: {dado[0]}, Título: {dado[1]}, "
                    f"Autor: {dado[2]}, Ano de publicação: {dado[3]}"
                )
            return True
        case "emprestimos":
            for dado in dados:
                print(
                    f"\nID: {dado[0]}, ID-user: {dado[1]}, "
                    f"ID-livro: {dado[2]}, Emprestado em: {dado[3]} "
                    f"Devolvido em: {dado[4]}"
                )
            return True
