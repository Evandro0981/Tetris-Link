import os
import sys

PASTA_SRC_ABS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src")
if PASTA_SRC_ABS not in sys.path:
    sys.path.insert(0, PASTA_SRC_ABS)

from config.configuracoes import *
from ranking import Ranking
import threading
import socket
import random
import json
import time

clientes = []

estado_easter_egg = {"ativo": False}

ultimo_id_peca = {EQUIPE_1: 0, EQUIPE_2: 0}

# Várias threads enviam para o mesmo socket: sem trava, mensagens grandes se misturam
trava_envio = threading.Lock()
trava_nomes = threading.Lock()
trava_pausa = threading.Lock()
trava_fim = threading.Lock()
ranking_online = Ranking()
estado_pausa = {
    "pausado": False,
    "autor_id": None,
    "autor_conn": None,
}
estado_nomes = {
    "em_selecao": False,
    "confirmados": set(),
    "atribuicoes": [],
    "nomes_equipes": {EQUIPE_1: "Equipe 1", EQUIPE_2: "Equipe 2"},
}
# Estado global do fim de partida
fim_de_jogo = {
    "pontos": {EQUIPE_1: None, EQUIPE_2: None},
    "revanche": set(),        # ids dos jogadores que já clicaram
    "total_jogadores": MAX_JOGADORES_MULTIPLAYER,
    "resultado_enviado": False,
}

def lidar_com_cliente(conn, endereco):
    print(f"[NOVA CONEXÃO] {endereco} conectado.")
    buffer = ""

    while True:
        try:
            dados = conn.recv(MAX_BUFFER_MENSAGEM).decode(CODIFICACAO)

            if not dados:
                break

            buffer += dados

            while '\n' in buffer:
                linha, buffer = buffer.split('\n', 1)
                linha = linha.strip()

                if not linha:
                    continue

                try:
                    msg = json.loads(linha)

                except json.JSONDecodeError:
                    continue

                tipo = msg.get("tipo")

                if tipo == "PAUSAR_JOGO":
                    with trava_pausa:
                        ja_pausado = estado_pausa["pausado"]
                        if not ja_pausado:
                            estado_pausa["pausado"] = True
                            estado_pausa["autor_id"] = msg.get("id")
                            estado_pausa["autor_conn"] = conn
                    if not ja_pausado:
                        enviar_para_todos(json.dumps({
                            "tipo": "JOGO_PAUSADO",
                            "autor_id": msg.get("id")
                        }) + '\n')
                    continue

                if tipo == "DESPAUSAR_JOGO":
                    with trava_pausa:
                        pode_despausar = estado_pausa["pausado"] and (
                            msg.get("id") == estado_pausa["autor_id"]
                            or conn == estado_pausa["autor_conn"]
                        )
                        if pode_despausar:
                            _resetar_estado_pausa()
                    if pode_despausar:
                        enviar_para_todos(json.dumps({"tipo": "JOGO_DESPAUSADO"}) + '\n')
                    continue

                if tipo == "CONFIRMAR_NOMES":
                    with trava_nomes:
                        if not estado_nomes["em_selecao"]:
                            continue
                        jogador_id = msg.get("id")
                        if jogador_id not in (0, 2):
                            continue
                        equipe_escolhida = EQUIPE_1 if jogador_id == 0 else EQUIPE_2
                        padrao = "Equipe 1" if equipe_escolhida == EQUIPE_1 else "Equipe 2"
                        nome_equipe = str(msg.get("nome_equipe", "")).strip()[:20] or padrao
                        estado_nomes["nomes_equipes"][equipe_escolhida] = nome_equipe
                        estado_nomes["confirmados"].add(equipe_escolhida)
                        confirmados = len(estado_nomes["confirmados"])
                        pronto = (
                            confirmados >= 2
                            and len(clientes) >= MAX_JOGADORES_MULTIPLAYER
                        )
                        atribuicoes = list(estado_nomes["atribuicoes"]) if pronto else None
                        if pronto:
                            estado_nomes["em_selecao"] = False
                            estado_nomes["confirmados"].clear()

                    enviar_para_todos(json.dumps({
                        "tipo": "ESPERA_INICIO",
                        "confirmados": confirmados,
                        "total": 2,
                    }) + '\n')
                    if pronto:
                        _iniciar_partida(atribuicoes)
                    continue

                if tipo in ("FIM_JOGO_REPORT", "PEDIR_REVANCHE", "VOLTAR_INICIO"):
                    if tipo == "FIM_JOGO_REPORT":
                        equipe = msg.get("equipe")
                        with trava_fim:
                            fim_de_jogo["pontos"][equipe] = msg.get("pontos", 0)
                            pronto = (
                                all(v is not None for v in fim_de_jogo["pontos"].values())
                                and not fim_de_jogo["resultado_enviado"]
                            )
                            if pronto:
                                fim_de_jogo["resultado_enviado"] = True
                                pontos_finais = dict(fim_de_jogo["pontos"])

                        if pronto:
                            with trava_nomes:
                                nomes_eq = dict(estado_nomes["nomes_equipes"])
                            nome_eq1 = nomes_eq.get(EQUIPE_1, "Equipe 1")
                            nome_eq2 = nomes_eq.get(EQUIPE_2, "Equipe 2")
                            ranking = ranking_online.registrar([
                                (nome_eq1, pontos_finais[EQUIPE_1]),
                                (nome_eq2, pontos_finais[EQUIPE_2]),
                            ])
                            enviar_para_todos(json.dumps({
                                "tipo": "RESULTADO_FINAL",
                                "pontos_eq1": pontos_finais[EQUIPE_1],
                                "pontos_eq2": pontos_finais[EQUIPE_2],
                                "nome_eq1": nome_eq1,
                                "nome_eq2": nome_eq2,
                                "ranking": ranking,
                            }) + '\n')

                    elif tipo == "PEDIR_REVANCHE":
                        fim_de_jogo["revanche"].add(msg.get("id"))

                        enviar_para_todos(json.dumps({
                            "tipo": "ESPERA_REVANCHE",
                            "confirmados": len(fim_de_jogo["revanche"]),
                            "total": fim_de_jogo["total_jogadores"],
                        }) + '\n')

                        if len(fim_de_jogo["revanche"]) >= fim_de_jogo["total_jogadores"]:
                            _iniciar_partida()

                    elif tipo == "VOLTAR_INICIO":
                        with trava_pausa:
                            permitido = (
                                not estado_pausa["pausado"]
                                or msg.get("id") == estado_pausa["autor_id"]
                                or conn == estado_pausa["autor_conn"]
                            )
                        if permitido:
                            _voltar_todos_ao_inicio()

                    continue

                if tipo in ("ACAO", "SOLICITAR_ATAQUE", "LINHA_ATAQUE", "FIM_JOGO"):
                    with trava_pausa:
                        if estado_pausa["pausado"]:
                            continue

                if tipo == "EASTER_EGG":
                    estado_easter_egg["ativo"] = True

                fazer_broadcast(linha + '\n', remetente=conn)

                if tipo == "GRID_SYNC":
                    equipe = msg.get("equipe")
                    id_peca = msg.get("id_peca", 0)

                    if id_peca > ultimo_id_peca.get(equipe, 0):
                        ultimo_id_peca[equipe] = id_peca

                        enviar_para_todos(json.dumps({
                            "tipo": "NOVA_PECA",
                            "equipe": equipe,
                            "peca": random.choice(list(TETROMINOS.keys()))
                        }) + '\n')

        except Exception as e:
            print(f"[ERRO] {e}")
            break

    print(f"[DESCONECTADO] Cliente {endereco} desconectou.")
    despausar_por_desconexao = False
    with trava_pausa:
        if estado_pausa["pausado"] and estado_pausa["autor_conn"] == conn:
            _resetar_estado_pausa()
            despausar_por_desconexao = True

    with trava_envio:
        if conn in clientes:
            clientes.remove(conn)
        fim_de_jogo['total_jogadores'] = len(clientes)
    conn.close()

    with trava_nomes:
        estava_em_selecao = estado_nomes["em_selecao"]
        estado_nomes["em_selecao"] = False
        estado_nomes["confirmados"].clear()
    if estava_em_selecao:
        _voltar_todos_ao_inicio()
    elif despausar_por_desconexao:
        enviar_para_todos(json.dumps({"tipo": "JOGO_DESPAUSADO"}) + '\n')

def fazer_broadcast(mensagem, remetente):
    dados = mensagem.encode(CODIFICACAO)

    with trava_envio:
        for cliente in list(clientes):
            if cliente != remetente:
                try:
                    cliente.sendall(dados)
                except Exception:
                    pass

def enviar_para_todos(mensagem):
    dados = mensagem.encode(CODIFICACAO)

    with trava_envio:
        for cliente in list(clientes):
            try:
                cliente.sendall(dados)
            except Exception:
                pass

def _resetar_estado_pausa():
    estado_pausa["pausado"] = False
    estado_pausa["autor_id"] = None
    estado_pausa["autor_conn"] = None

def _resetar_estado_fim_de_jogo():
    fim_de_jogo["pontos"] = {EQUIPE_1: None, EQUIPE_2: None}
    fim_de_jogo["revanche"] = set()
    fim_de_jogo["resultado_enviado"] = False
    ultimo_id_peca[EQUIPE_1] = 0
    ultimo_id_peca[EQUIPE_2] = 0
    with trava_pausa:
        _resetar_estado_pausa()

def _resetar_estado_nomes():
    with trava_nomes:
        estado_nomes["em_selecao"] = False
        estado_nomes["confirmados"].clear()
        estado_nomes["atribuicoes"] = []
        estado_nomes["nomes_equipes"] = {EQUIPE_1: "Equipe 1", EQUIPE_2: "Equipe 2"}

def _enviar_tela_nomes():
    """Envia a tela de inserção de nomes e equipes após validar os 4 jogadores."""
    _resetar_estado_fim_de_jogo()
    papeis_eq1 = list(PAPEIS_EQUIPE_1)
    random.shuffle(papeis_eq1)

    papeis_eq2 = list(PAPEIS_EQUIPE_2)
    random.shuffle(papeis_eq2)

    atribuicoes = [papeis_eq1[0], papeis_eq1[1], papeis_eq2[0], papeis_eq2[1]]
    with trava_nomes:
        estado_nomes["em_selecao"] = True
        estado_nomes["confirmados"].clear()
        estado_nomes["atribuicoes"] = list(atribuicoes)
        estado_nomes["nomes_equipes"] = {EQUIPE_1: "Equipe 1", EQUIPE_2: "Equipe 2"}

    for idx, cliente_conn in enumerate(list(clientes)):
        msg_nomes = json.dumps({
            "tipo": "TELA_NOMES",
            "papel": atribuicoes[idx],
            "id": idx,
            "escolhe_nome_equipe": idx in (0, 2),
            "total": 2,
        }) + '\n'
        try:
            with trava_envio:
                cliente_conn.sendall(msg_nomes.encode(CODIFICACAO))
        except Exception as e:
            print(f"Erro ao enviar tela de nomes para o jogador {idx}: {e}")

def _iniciar_partida(atribuicoes_fixas=None):
    """Sorteia novos papéis/peças e envia INICIAR_JOGO para todos."""
    _resetar_estado_fim_de_jogo()
    if atribuicoes_fixas:
        atribuicoes = list(atribuicoes_fixas)
    else:
        papeis_eq1 = list(PAPEIS_EQUIPE_1)
        random.shuffle(papeis_eq1)

        papeis_eq2 = list(PAPEIS_EQUIPE_2)
        random.shuffle(papeis_eq2)

        atribuicoes = [papeis_eq1[0], papeis_eq1[1], papeis_eq2[0], papeis_eq2[1]]

    pecas_iniciais_eq1 = [random.choice(list(TETROMINOS.keys())) for _ in range(TOTAL_PECAS_SORTEADAS)]
    pecas_iniciais_eq2 = [random.choice(list(TETROMINOS.keys())) for _ in range(TOTAL_PECAS_SORTEADAS)]

    with trava_nomes:
        nomes_eq = dict(estado_nomes["nomes_equipes"])

    for idx, cliente_conn in enumerate(list(clientes)):
        msg_inicio = json.dumps({
            "tipo": "INICIAR_JOGO",
            "papel": atribuicoes[idx],
            "id": idx,
            "pecas_eq1": pecas_iniciais_eq1,
            "pecas_eq2": pecas_iniciais_eq2,
            "nome_eq1": nomes_eq.get(EQUIPE_1, "Equipe 1"),
            "nome_eq2": nomes_eq.get(EQUIPE_2, "Equipe 2"),
        }) + '\n'

        try:
            with trava_envio:
                cliente_conn.sendall(msg_inicio.encode(CODIFICACAO))
        except Exception as e:
            print(f"Erro ao enviar início para o jogador {idx}: {e}")

        if estado_easter_egg["ativo"]:
            enviar_para_todos(json.dumps({"tipo": "EASTER_EGG"}) + '\n')
            estado_easter_egg["ativo"] = False

def _voltar_todos_ao_inicio():
    enviar_para_todos(json.dumps({"tipo": "VOLTAR_INICIO_FORCADO"}) + '\n')
    _resetar_estado_fim_de_jogo()
    _resetar_estado_nomes()

def iniciar_servidor():
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind((HOST, PORT))
    servidor.listen(MAX_JOGADORES_MULTIPLAYER)
    print(f"[INICIANDO] Servidor escutando no IP {HOST}:{PORT}")

    while True:
        if len(clientes) >= MAX_JOGADORES_MULTIPLAYER:
            time.sleep(TEMPO_ESPERA_SERVIDOR_CHEIO)  # evita laço ocupando 100% da CPU com a sala cheia
            continue

        conn, addr = servidor.accept()
        conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)

        with trava_envio:
            clientes.append(conn)
            fim_de_jogo['total_jogadores'] = len(clientes)

        thread = threading.Thread(target=lidar_com_cliente, args=(conn, addr), daemon=True)
        thread.start()

        if len(clientes) == MAX_JOGADORES_MULTIPLAYER:
            print("[SERVIDOR CHEIO] 4 jogadores conectados. Enviando tela de nomes...")
            _enviar_tela_nomes()

if __name__ == "__main__":
    iniciar_servidor()
