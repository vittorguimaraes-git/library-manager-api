from library_manager.services.services import Services
from library_manager.utils.utils import criar_menu


def main():
    """Executa o menu interativo e encaminha as ações aos serviços."""
    services = Services()
    services.criar_banco()

    while True:
        opcao = criar_menu()

        match opcao:
            case 1:
                nome = input("Nome: ")
                email = input("E-mail: ")
                services.cadastrar_usuario(nome, email)
                print()
            case 2:
                livro = input("Titulo do livro: ")
                autor = input("Autor do livro: ")
                ano_publicacao = int(input("Ano de publicação: "))
                services.cadastrar_livro(livro, autor, ano_publicacao)
                print()
            case 3:
                email = input("E-mail do usuário: ")
                titulo = input("Titulo do livro: ")
                data = input("Data: ").strip()
                services.registrar_emprestimo(email, titulo, data)
                print()
            case 4:
                id_livro = int(input("ID do livro: "))
                data_devolucao = input("Data da devolução: ").strip()
                services.registrar_devolucao(id_livro, data_devolucao)
                print()
            case 5:
                break
            case _:
                print("Escolha uma opção entre 1 e 5.")

if __name__ == "__main__":
    main()
