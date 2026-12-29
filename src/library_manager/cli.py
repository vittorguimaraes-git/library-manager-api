from library_manager import Emprestimo, Livro, Services, Usuario
from library_manager.exceptions import ErroGerenciadorBiblioteca


def _criar_menu() -> int:
    print(
        "\n1. Cadastrar usuário\n"
        "2. Cadastrar livro\n"
        "3. Registrar empréstimo\n"
        "4. Registrar devolução\n"
        "5. Buscar usuário\n"
        "6. Buscar livro\n"
        "7. Buscar empréstimos ativo\n"
        "8. Buscar dados da tabela\n"
        "0. Sair\n"
    )
    opcao = int(input("Escolha uma opção: "))
    print()
    return opcao


def _mostrar_dados(obj: object) -> None:
    if isinstance(obj, Usuario):
        print(f"ID: {obj.id}, Nome: {obj.nome}, E-mail: {obj.email}")
    elif isinstance(obj, Livro):
        print(
            f"ID: {obj.id}, "
            f"Título: {obj.titulo}, "
            f"Autor: {obj.autor}, "
            f"Ano de publicação: {obj.ano_publicacao}"
        )
    elif isinstance(obj, Emprestimo):
        print(
            f"ID: {obj.id}, "
            f"ID do usuário: {obj.id_usuario}, "
            f"ID do livro: {obj.id_livro}, "
            f"Emprestado em: {obj.emprestado_em}, "
            f"Devolvido em: {obj.devolvido_em or 'Não devolvido'}"
        )


def _mostrar_tabela(
    dados: list[Usuario] | list[Livro] | list[Emprestimo],
) -> None:
    if not dados:
        print("Nenhum registro encontrado.")
        return

    for dado in dados:
        _mostrar_dados(dado)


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
            try:
                id_livro = int(input("ID do livro: "))
            except ValueError:
                print("O ID deve ser um número inteiro.\n")
                return True
            data = input("Data: ").strip()
            if services.registrar_emprestimo(email, id_livro, data):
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
                _mostrar_dados(busca)
        case 6:
            titulo = input("Titulo do livro: ").strip()
            busca = services.buscar_livro(titulo)
            if not busca:
                print(
                    f"Não foi possível encontrar o livro '{titulo}'; "
                    "confira os dados."
                )
            else:
                _mostrar_tabela(busca)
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
                _mostrar_dados(busca)
        case 8:
            tabela = input(
                "Qual tabela deseja consultar: [Livros, Emprestimos, Usuarios.] "
            )
            tabela = tabela.strip().lower()
            _mostrar_tabela(services.buscar(tabela))
        case 0:
            return False
        case _:
            print("Escolha uma opção entre 0 e 8.")

    return True


def main(services: Services | None = None) -> None:
    """Executa o menu interativo e encaminha as ações aos serviços."""
    try:
        if services is None:
            services = Services()
        services.criar_banco()
    except ErroGerenciadorBiblioteca as erro:
        print(
            "Erro ao inicializar o banco "
            f"[{type(erro).__name__}]: {erro}"
        )
        return
    except (EOFError, KeyboardInterrupt):
        print("\nEncerrando o Library Manager.")
        return

    while True:
        try:
            opcao = _criar_menu()
        except ValueError:
            print("Digite o número de uma opção válida.")
            continue
        except (EOFError, KeyboardInterrupt):
            print("\nEncerrando o Library Manager.")
            break

        try:
            if not _executar_opcao(services, opcao):
                break
        except ErroGerenciadorBiblioteca as erro:
            print(f"Erro [{type(erro).__name__}]: {erro}\n")
        except (EOFError, KeyboardInterrupt):
            print("\nEncerrando o Library Manager.")
            break


if __name__ == "__main__":
    main()
