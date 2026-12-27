from library_manager import Services
from library_manager.exceptions import ErroGerenciadorBiblioteca
from library_manager.utils.utils import criar_menu, mostrar_dados


def _executar_opcao(services: Services, opcao: int) -> bool:
    match opcao:
        case 1:
            nome = input("Nome: ")
            email = input("E-mail: ")
            if services.cadastrar_usuario(nome, email):
                print("Usuário cadastrado com sucesso.")
            else:
                print("Não foi possível cadastrar o usuário; confira os dados.")
            print()
        case 2:
            try:
                livro = input("Titulo do livro: ")
                autor = input("Autor do livro: ")
                ano_publicacao = int(input("Ano de publicação: "))
            except ValueError:
                print("Ano precisa ser um número inteiro.\n")
                return True

            if services.cadastrar_livro(livro, autor, ano_publicacao):
                print("Livro cadastrado com sucesso.")
            else:
                print("Não foi possível cadastrar o livro; confira os dados.")
            print()
        case 3:
            email = input("E-mail do usuário: ")
            titulo = input("Titulo do livro: ")
            data = input("Data: ").strip()
            if services.registrar_emprestimo(email, titulo, data):
                print("Empréstimo registrado com sucesso.")
            else:
                print("Não foi possível registrar o empréstimo; confira os dados.")
            print()
        case 4:
            try:
                id_livro = int(input("ID do livro: "))
            except ValueError:
                print("O ID deve ser um número inteiro.\n")
                return True

            data_devolucao = input("Data da devolução: ").strip()
            if services.registrar_devolucao(id_livro, data_devolucao):
                print("Devolução registrada com sucesso.")
            else:
                print("Não foi possível registrar a devolução; confira os dados.")
            print()
        case 5:
            usuario = input("E-mail do usuário: ").strip()
            busca = services.buscar_usuario(usuario)
            if busca is None:
                print(
                    f"Não foi possível encontrar o usuário '{usuario}'; "
                    "confira os dados."
                )
            else:
                mostrar_dados(busca)
        case 6:
            titulo = input("Titulo do livro: ").strip()
            busca = services.buscar_livro(titulo)
            if busca is None:
                print(
                    f"Não foi possível encontrar o livro '{titulo}'; "
                    "confira os dados."
                )
            else:
                mostrar_dados(busca)
        case 7:
            try:
                id_livro = int(input("ID do livro: "))
            except ValueError:
                print("O ID deve ser um número inteiro.\n")
                return True

            busca = services.buscar_emprestimo_ativo(id_livro)
            if busca is None:
                print(
                    "Não foi possível encontrar um empréstimo ativo do "
                    f"livro com o ID '{id_livro}'; confira os dados."
                )
            else:
                mostrar_dados(busca)
        case 8:
            tabela = input(
                "Qual tabela deseja consultar: [Livros, Emprestimos, Usuarios.] "
            )
            if not services.buscar(tabela.strip().lower()):
                print(
                    "Não foi possível coletar dados da tabela; "
                    "confira os dados na tabela."
                )
        case 0:
            return False
        case _:
            print("Escolha uma opção entre 0 e 8.")

    return True


def main(services: Services | None = None) -> None:
    """Executa o menu interativo e encaminha as ações aos serviços."""
    if services is None:
        services = Services()

    services.criar_banco()

    while True:
        try:
            opcao = criar_menu()
        except ValueError:
            print("Digite o número de uma opção válida.")
            continue

        try:
            if not _executar_opcao(services, opcao):
                break
        except ErroGerenciadorBiblioteca as erro:
            print(f"Erro: {erro}\n")


if __name__ == "__main__":
    main()
