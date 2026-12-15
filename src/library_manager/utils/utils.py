def validar_nome(nome):
    if '-' in nome.strip() or '_' in nome.strip():
        return False

    elif any(letra.isdigit() for letra in nome.strip()):
        return False

    return True


