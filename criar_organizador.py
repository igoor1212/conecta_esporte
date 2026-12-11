"""Cria a conta de organizador. Execute: python criar_organizador.py"""
from getpass import getpass

import database
from servicos import usuarios


def main():
    database.inicializar()
    nome = input("Nome: ")
    email = input("E-mail: ")
    telefone = input("Telefone com DDD: ")
    senha = getpass("Senha (não aparece ao digitar): ")
    aracaju = database.consultar("SELECT id FROM municipios WHERE nome='Aracaju'")[0]["id"]
    try:
        usuarios.cadastrar(nome, None, email, telefone, senha, aracaju, [], papel="organizador")
    except ValueError as erro:
        print("Erro:", erro)
    else:
        print("Organizador criado! Faça login no site.")


if __name__ == "__main__":
    main()
