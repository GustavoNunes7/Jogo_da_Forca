# Jogo da Forca

Projeto educacional desenvolvido em Python com arquitetura cliente-servidor e comunicacao por sockets TCP.

## Sobre o projeto

O servidor controla a logica das partidas: sorteia a palavra, seleciona a categoria, valida as letras, contabiliza os erros e informa o estado do jogo. O cliente apresenta a partida no terminal e envia as tentativas ao servidor.

Cada cliente conectado possui uma partida independente. O servidor utiliza threads para atender varios jogadores simultaneamente.

## Funcionalidades

- Comunicacao cliente-servidor com sockets TCP.
- Troca de mensagens no formato JSON, delimitadas por quebra de linha.
- Categorias: frutas, animais, tecnologia e esportes.
- Seis tentativas de erro.
- Desenho progressivo da forca.
- Validacao de entradas e bloqueio de letras repetidas.
- Partidas independentes para clientes simultaneos.
- Opcao de iniciar outra partida na mesma conexao.

## Requisitos

- Python 3.9 ou superior.
- Nenhuma biblioteca externa e necessaria.

## Estrutura

```text
Jogo_da_Forca/
├── servidor.py
├── cliente.py
└── README.md
```

## Como executar

Abra dois terminais na pasta do projeto.

### 1. Inicie o servidor

Windows:

```bash
python servidor.py
```

Linux/macOS:

```bash
python3 servidor.py
```

### 2. Inicie o cliente

Em outro terminal:

Windows:

```bash
python cliente.py
```

Linux/macOS:

```bash
python3 cliente.py
```

Para conectar mais jogadores no mesmo computador, abra outros terminais e execute o cliente novamente.

## Conexao em rede local

Por padrao, o cliente usa `127.0.0.1`, que representa o proprio computador. Para conectar de outro computador na mesma rede:

1. Inicie o servidor no computador que hospedara a partida.
2. Descubra o endereco IPv4 local desse computador.
3. Altere a constante `HOST` em `cliente.py` para esse endereco.
4. Permita a comunicacao pela porta TCP 5000 no firewall, se necessario.

O servidor escuta em todas as interfaces de rede usando `0.0.0.0`.

## Protocolo de comunicacao

As mensagens sao objetos JSON enviados como linhas terminadas em `\n`.

Tipos de mensagem do cliente:
- `guess`: envia uma letra.
- `replay`: informa se o jogador deseja iniciar outra partida.

Tipos de mensagem do servidor:
- `welcome`: mensagem inicial.
- `state`: categoria, palavra parcialmente revelada, letras usadas, erros, desenho e resultado.

## Observacoes

Este repositorio e uma base funcional para estudo e demonstracao. Antes de utilizar em uma apresentacao, teste o fluxo de vitoria, derrota, entradas invalidas, reconexao e multiplos clientes no ambiente em que sera executado.

## Tecnologias

- Python
- Sockets TCP
- JSON
- Threading
