<p align="center">
  <img src="src/img/banner.png" alt="Banner do jogo TetraLink" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3">
  <img src="https://img.shields.io/badge/Pygame-2.x-2E8B57?style=for-the-badge" alt="Pygame">
  <img src="https://img.shields.io/badge/Rede-TCP%20Sockets%20%C2%B7%20Porta%205555-82AAFF?style=for-the-badge" alt="TCP Sockets porta 5555">
  <img src="https://img.shields.io/badge/Modos-2vs2%20Rede%20%7C%201vs1%20Local-D97706?style=for-the-badge" alt="Modos 2vs2 Rede e 1vs1 Local">
</p>

# TetraLink

**TetraLink** é um jogo de Tetris multiplayer cooperativo e competitivo em Python e Pygame, desenvolvido para a disciplina de Sistemas Distribuídos do IF Sudeste MG — *Campus* Barbacena.

A proposta principal é o modo **2 vs 2 em rede** via TCP Sockets, no qual cada dupla controla o mesmo tabuleiro e a mesma peça em tempo real com papéis divididos: enquanto um jogador movimenta e acelera a queda da peça, o outro decide a rotação. O projeto também inclui um modo **1 vs 1 local** para partidas diretas no mesmo teclado.

---

## Como o jogo funciona

### Modos de jogo

- **2 versus 2 (em rede):** 4 jogadores se conectam ao servidor (os 2 primeiros formam a Equipe 1 e os 2 seguintes formam a Equipe 2). Antes de iniciar, o servidor sorteia dentro de cada dupla quem ficará com **MOVIMENTO** e quem ficará com **ROTAÇÃO**.
- **1 versus 1 (local):** não precisa de servidor. Dois jogadores disputam lado a lado no mesmo teclado controlando seus próprios tabuleiros até ambos encerrarem a partida.

### Ataque, velocidade e pontuação

- **Linhas de ataque:** sempre que uma equipe completa linhas horizontais, o adversário recebe uma linha cinza na base do tabuleiro com buracos aleatórios, empurrando a pilha para cima.
- **Aceleração progressiva:** a velocidade inicial de queda é de `400 ms` e fica 10% mais rápida a cada 3 linhas completadas (`level +1`).
- **Pontuação:** quanto mais linhas limpas de uma só vez, maior o multiplicador pelo nível atual:
  - 1 linha: `40 × level`
  - 2 linhas: `100 × level`
  - 3 linhas: `300 × level`
  - 4 linhas (Tetris): `1200 × level`

### Recursos da interface

- Configuração visual do **IP do servidor** diretamente na tela inicial (padrão `127.0.0.1`).
- Manual interno **Como Jogar** paginado dentro do próprio jogo.
- Escolha de nome das equipes e contagem regressiva de 10 segundos exibindo equipe, função sorteada e teclas válidas.
- Botões de pausa e silenciamento de áudio durante a partida, além de tela final com revanche (sorteando novamente as duplas no modo em rede).
- Easter egg ativado pelo Konami Code (`↑ ↑ ↓ ↓ ← → ← → B A`) na tela inicial.

---

## Controles

| Ação | Equipe 1 / Local Esq. | Equipe 2 / Local Dir. | Função no 2 vs 2 |
| --- | --- | --- | --- |
| Mover para os lados | `A` / `D` | `←` / `→` | **MOVIMENTO** |
| Acelerar queda | `S` | `↓` | **MOVIMENTO** |
| Girar peça (90°) | `W` | `↑` | **ROTAÇÃO** |
| Pausar partida | `Esc` | `Esc` | Qualquer jogador |

> No modo **2 vs 2 em rede**, tanto as teclas `WASD` quanto as setas direcionais funcionam para a sua função na dupla.

---

## Instalação

Certifique-se de ter o **Python 3** instalado e instale a biblioteca `pygame`:

```bash
git clone https://github.com/Evandro0981/Tetris-Link.git
cd Tetris-Link
pip install pygame
```

---

## Como jogar

### Modo 1 vs 1 (local)

Execute apenas o cliente a partir da raiz do projeto e clique em **1 VERSUS 1**:

```bash
python main.py
```

### Modo 2 vs 2 (em rede)

1. Em um computador da rede, inicie o servidor (ele escuta na porta TCP `5555`):

```bash
python servidor.py
```

2. Nos computadores dos 4 jogadores (ou em 4 terminais na mesma máquina para testar localmente), inicie o cliente:

```bash
python main.py
```

3. Na tela inicial, digite o IP do computador onde o servidor está rodando no campo **IP DO SERVIDOR** (mantenha `127.0.0.1` se estiver testando tudo na mesma máquina) e clique em **2 VERSUS 2**.
4. Assim que os 4 jogadores estiverem conectados, a seleção de nomes e a partida começam automaticamente.
