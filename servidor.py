import socket
import threading
import random
import json

# ==========================================
# CONFIGURACOES DO SERVIDOR
# ==========================================

HOST = "0.0.0.0"
PORTA = 5000
MAX_ERROS = 6

PALAVRAS = {
    "Frutas": ["banana", "abacaxi", "morango", "laranja", "manga", "uva"],
    "Animais": ["capivara", "cachorro", "elefante", "girafa", "tartaruga", "golfinho"],
    "Tecnologia": ["python", "computador", "internet", "teclado", "programacao", "software"],
    "Esportes": ["futebol", "basquete", "natacao", "voleibol", "tenis"],
}

DESENHOS = [
    """
       _______
       |     |
       |
       |
       |
       |
    ___|___
    """,
    """
       _______
       |     |
       |     O
       |
       |
       |
    ___|___
    """,
    """
       _______
       |     |
       |     O
       |     |
       |
       |
    ___|___
    """,
    """
       _______
       |     |
       |     O
       |    /|
       |
       |
    ___|___
    """,
    """
       _______
       |     |
       |     O
       |    /|\\
       |
       |
    ___|___
    """,
    """
       _______
       |     |
       |     O
       |    /|\\
       |    /
       |
    ___|___
    """,
    """
       _______
       |     |
       |     O
       |    /|\\
       |    / \\
       |
    ___|___
    """,
]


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
# LOGICA DA PARTIDA
# ==========================================

def criar_partida():
    categoria = random.choice(list(PALAVRAS))
    palavra = random.choice(PALAVRAS[categoria])

    return {
        "palavra": palavra,
        "categoria": categoria,
        "letras": set(),
        "erros": 0,
        "feedback": "Boa sorte! Descubra a palavra.",
    }


def obter_estado(partida):
    palavra = partida["palavra"]
    letras = partida["letras"]
    erros = partida["erros"]

    descoberta = [
        letra if letra in letras else "_"
        for letra in palavra
    ]

    venceu = "_" not in descoberta
    perdeu = erros >= MAX_ERROS

    return {
        "type": "state",
        "categoria": partida["categoria"],
        "palavra": " ".join(descoberta),
        "letras": sorted(letras),
        "erros": erros,
        "max_erros": MAX_ERROS,
        "desenho": DESENHOS[erros],
        "feedback": partida["feedback"],
        "finalizado": venceu or perdeu,
        "resultado": "vitoria" if venceu else "derrota" if perdeu else None,
        "palavra_final": palavra if venceu or perdeu else None,
    }


def processar_letra(partida, letra):
    letra = letra.strip().lower()

    if len(letra) != 1 or not letra.isalpha():
        partida["feedback"] = "Digite apenas uma letra valida!"
        return

    if letra in partida["letras"]:
        partida["feedback"] = f"A letra '{letra}' ja foi utilizada!"
        return

    partida["letras"].add(letra)

    if letra in partida["palavra"]:
        partida["feedback"] = f"Acertou! A letra '{letra}' esta na palavra."
    else:
        partida["erros"] += 1
        partida["feedback"] = f"Errou! A letra '{letra}' nao esta na palavra."


# ==========================================
# CICLO DE UMA PARTIDA
# ==========================================

def jogar(conexao, leitor):
    partida = criar_partida()

    enviar(conexao, {
        "type": "welcome",
        "mensagem": "Conectado ao servidor do Jogo da Forca!",
    })

    while True:
        estado = obter_estado(partida)
        enviar(conexao, estado)

        if estado["finalizado"]:
            break

        dados = receber(leitor)
        if dados is None:
            return False

        if not isinstance(dados, dict) or dados.get("type") != "guess":
            partida["feedback"] = "Mensagem invalida."
            continue

        letra = dados.get("letra", "")
        if not isinstance(letra, str):
            partida["feedback"] = "Entrada invalida."
            continue

        processar_letra(partida, letra)

    dados = receber(leitor)
    if not isinstance(dados, dict):
        return False

    return dados.get("type") == "replay" and dados.get("resposta") == "s"


# ==========================================
# ATENDIMENTO DOS CLIENTES
# ==========================================

def atender_cliente(conexao, endereco):
    print(f"[CONECTADO] Jogador: {endereco}")

    try:
        with conexao:
            with conexao.makefile("r", encoding="utf-8") as leitor:
                while True:
                    continuar = jogar(conexao, leitor)
                    if not continuar:
                        break
                    print(f"[NOVA PARTIDA] Jogador: {endereco}")

    except (ConnectionError, OSError, json.JSONDecodeError) as erro:
        print(f"[ERRO] {endereco}: {erro}")

    finally:
        print(f"[DESCONECTADO] Jogador: {endereco}")


# ==========================================
# INICIALIZACAO DO SERVIDOR
# ==========================================

def iniciar_servidor():
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind((HOST, PORTA))
    servidor.listen()

    print("=" * 45)
    print("       SERVIDOR - JOGO DA FORCA")
    print("=" * 45)
    print(f"Servidor iniciado na porta {PORTA}.")
    print("Aguardando jogadores...\n")

    try:
        while True:
            conexao, endereco = servidor.accept()
            thread = threading.Thread(
                target=atender_cliente,
                args=(conexao, endereco),
                daemon=True,
            )
            thread.start()

    except KeyboardInterrupt:
        print("\nServidor encerrado.")

    finally:
        servidor.close()


if __name__ == "__main__":
    iniciar_servidor()
