import socket
import json

# ==========================================
# CONFIGURACOES DO CLIENTE
# ==========================================

HOST = "127.0.0.1"
PORTA = 5000


# ==========================================
# COMUNICACAO JSON POR LINHA
# ==========================================

def enviar(conexao, dados):
    mensagem = json.dumps(dados, ensure_ascii=False)
    conexao.sendall((mensagem + "\n").encode("utf-8"))


def receber(leitor):
    linha = leitor.readline()
    if not linha:
        return None
    return json.loads(linha)


# ==========================================
# INTERFACE NO TERMINAL
# ==========================================

def mostrar_estado(estado):
    print("\n" * 2)
    print("=" * 45)
    print("             JOGO DA FORCA")
    print("=" * 45)
    print(f"\nCategoria: {estado['categoria']}")
    print(estado["desenho"])
    print("Palavra:", estado["palavra"])

    letras = estado["letras"]
    print("Letras utilizadas:", ", ".join(letras) if letras else "Nenhuma")
    print(f"\nErros: {estado['erros']}/{estado['max_erros']}")
    print("-" * 45)
    print(estado["feedback"])
    print("-" * 45)


def mostrar_resultado(estado):
    if estado["resultado"] == "vitoria":
        print("\nPARABENS! VOCE VENCEU!")
    else:
        print("\nFIM DE JOGO!")

    print(f"A palavra era: {estado['palavra_final']}")


# ==========================================
# EXECUCAO DA PARTIDA
# ==========================================

def jogar(conexao, leitor):
    while True:
        estado = receber(leitor)

        if estado is None:
            print("O servidor encerrou a conexao.")
            return False

        if estado.get("type") == "welcome":
            print(estado["mensagem"])
            continue

        if estado.get("type") != "state":
            continue

        mostrar_estado(estado)

        if estado["finalizado"]:
            mostrar_resultado(estado)

            resposta = input("\nDeseja jogar novamente? (S/N): ").strip().lower()
            enviar(conexao, {
                "type": "replay",
                "resposta": resposta,
            })
            return resposta == "s"

        letra = input("\nDigite uma letra: ").strip().lower()
        enviar(conexao, {
            "type": "guess",
            "letra": letra,
        })


# ==========================================
# CONEXAO COM O SERVIDOR
# ==========================================

def iniciar_cliente():
    print("=" * 45)
    print("       JOGO DA FORCA - CLIENTE")
    print("=" * 45)

    try:
        with socket.create_connection((HOST, PORTA), timeout=10) as cliente:
            cliente.settimeout(None)
            print("\nConectado ao servidor!")

            with cliente.makefile("r", encoding="utf-8") as leitor:
                while jogar(cliente, leitor):
                    print("\nIniciando uma nova partida...")

        print("\nObrigado por jogar!")

    except ConnectionRefusedError:
        print("\nNao foi possivel conectar ao servidor.")
        print("Verifique se o servidor esta iniciado.")

    except (ConnectionError, OSError, json.JSONDecodeError) as erro:
        print(f"\nA conexao foi interrompida: {erro}")


if __name__ == "__main__":
    iniciar_cliente()
