import os
import sys

PASTA_SRC_ABS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src")
if PASTA_SRC_ABS not in sys.path:
    sys.path.insert(0, PASTA_SRC_ABS)

from config.configuracoes import *
from config.audios import MUSICAS, MUSICA_TEMA
from random import choice

# componentes
from gerenciador_musicas import GerenciadorMusicas
from botao_mudo import BotaoMudo
from botao_pausa import BotaoPausa
from tela_fim_de_jogo import TelaFimDeJogo
from tela_pausa import TelaPausa
from feedback_texto import FeedbackTexto
from tela_inicial import TelaInicial
from tela_nomes import TelaNomes
from pontuacao import Pontuacao
from rede import ClienteRede
from previa import Previa
from jogo import Jogo

# Deixa o ícone ser exibido corretamente na barra de tarefas do Windows
import ctypes

from easter_egg import arco_iris

sys.stdout.reconfigure(encoding='utf-8')

if sys.platform == "win32":
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
        APP_USER_MODEL_ID
    )

class Main:
    def __init__(self):
        pygame.init()

        # Carrega o ícone
        icone = pygame.image.load(os.path.join(PASTA_SRC_ABS, PATH_ICON_GAME))

        # Define o ícone da janela
        pygame.display.set_icon(icone)
        # Feedback de texto
        self.feedback = FeedbackTexto()

        # musica de fundo
        self.gerenciador_musicas = GerenciadorMusicas(MUSICAS)
        self.gerenciador_musicas.tocar(MUSICA_TEMA)

        # Criando a superfície do jogo
        self.janela = pygame.display.set_mode((LARGURA_JANELA, ALTURA_JANELA), pygame.RESIZABLE)
        self.exibir_superficie = pygame.Surface((LARGURA_JANELA, ALTURA_JANELA))
        self.relogio = pygame.time.Clock()
        pygame.display.set_caption(TITULO_JANELA)
        self.fonte_status = pygame.font.SysFont(FONTES_SISTEMA, TAMANHO_FONTE_INFORMACOES, bold=True)
        self.fonte_teclas_countdown = pygame.font.SysFont(FONTES_SISTEMA, TAMANHO_FONTE_TECLAS_COUNTDOWN, bold=True)
        self.fonte_equipe_countdown, self.fonte_funcao_countdown = self._carregar_fontes_countdown()
        self.imagem_peca_t = self._carregar_peca_t()

        # Conexão de Rede
        self.rede = ClienteRede()

        
        self.estado = ESTADO_MENU
        self.tela_inicial = TelaInicial(self.exibir_superficie, self.abrir_tela_nomes_1v1, self.rede, self.obter_pos_mouse, ao_konami=self.ativar_arco_iris)
        self.tela_nomes = TelaNomes(
            self.exibir_superficie,
            ao_confirmar_1v1=self.confirmar_nomes_1v1,
            ao_confirmar_2v2=self.confirmar_nomes_2v2,
            ao_voltar=self.pedir_voltar_inicio,
            obter_pos_mouse=self.obter_pos_mouse,
        )
        self.nomes_exibicao = ["Player 1", "Player 2"]
        self.tela_fim = TelaFimDeJogo(self.exibir_superficie, ao_revanche=self.pedir_revanche, ao_voltar_inicio=self.pedir_voltar_inicio, obter_pos_mouse=self.obter_pos_mouse)
        self.tela_pausa = TelaPausa(self.exibir_superficie, ao_continuar=self.solicitar_despausar, ao_voltar_inicio=self.pedir_voltar_inicio, obter_pos_mouse=self.obter_pos_mouse)
        self.botao_mudo = BotaoMudo(
            self.exibir_superficie,
            ao_alternar=self.gerenciador_musicas.alternar_mudo,
            esta_mutado=self.gerenciador_musicas.esta_mutado,
            obter_pos_mouse=self.obter_pos_mouse,
        )
        self.botao_pausa = BotaoPausa(
            self.exibir_superficie,
            ao_pausar=self.solicitar_pausa,
            pode_pausar=lambda: self.estado == ESTADO_JOGANDO,
            obter_pos_mouse=self.obter_pos_mouse,
        )

        self._revanche_pedida = False
        self._tempo_pausa_ms = None
        self._pausa_solicitada = False

        # Equipe 1 (Esquerda)
        self.jogo1 = None
        self.pontuacao1 = None
        self.previa1 = None
        self.proximas_pecas1 = []

        # Equipe 2 (Direita)
        self.jogo2 = None
        self.pontuacao2 = None
        self.previa2 = None
        self.proximas_pecas2 = []

    def ativar_arco_iris(self, enviar_para_rede=True):
        ''' Liga o easter egg e, se estiver em rede, avisa os outros jogadores '''
        arco_iris.ativar()
        self.tela_inicial.mostrar_mensagem_easter_egg()
        if enviar_para_rede and self.rede.conectado:
            self.rede.enviar({"tipo": "EASTER_EGG"})

    def abrir_tela_nomes_1v1(self):
        self._tempo_pausa_ms = None
        self._pausa_solicitada = False
        self.gerenciador_musicas.retomar_musica()
        self.tela_nomes.configurar_1v1()
        self.estado = ESTADO_NOMES

    def abrir_tela_nomes_2v2(self, papel, escolhe_nome_equipe=True, total=2):
        self._tempo_pausa_ms = None
        self._pausa_solicitada = False
        self.gerenciador_musicas.retomar_musica()
        self.tela_nomes.configurar_2v2(papel, escolhe_nome_equipe, total)
        self.estado = ESTADO_NOMES

    def confirmar_nomes_1v1(self, nomes):
        self.nomes_exibicao = list(nomes)
        self.iniciar_jogo()

    def confirmar_nomes_2v2(self, nome_equipe):
        if self.rede.conectado:
            self.rede.enviar({
                "tipo": "CONFIRMAR_NOMES",
                "id": self.rede.id,
                "nome_equipe": nome_equipe,
            })

    def iniciar_jogo(self, pecas_eq1=None, pecas_eq2=None):
        if pecas_eq1 and pecas_eq2:
            self.proximas_pecas1 = list(pecas_eq1)
            self.proximas_pecas2 = list(pecas_eq2)
        else:
            self.proximas_pecas1 = [choice(list(TETROMINOS.keys())) for _ in range(TOTAL_PECAS_SORTEADAS)]
            self.proximas_pecas2 = [choice(list(TETROMINOS.keys())) for _ in range(TOTAL_PECAS_SORTEADAS)]

        self.feedback.limpar()

        # Instancia Equipe 1
        self.jogo1 = Jogo(self.get_proximas_pecas_1, self.atualiza_pontos_1, self.rede, offset_x=OFFSET_EQ1, equipe=EQUIPE_1, superficie=self.exibir_superficie, gerenciador_musicas=self.gerenciador_musicas)
        self.pontuacao1 = Pontuacao(offset_x=OFFSET_EQ1, superficie=self.exibir_superficie)
        self.previa1 = Previa(offset_x=OFFSET_EQ1, superficie=self.exibir_superficie)

        # Instancia Equipe 2
        self.jogo2 = Jogo(self.get_proximas_pecas_2, self.atualiza_pontos_2, self.rede, offset_x=OFFSET_EQ2, equipe=EQUIPE_2, superficie=self.exibir_superficie, gerenciador_musicas=self.gerenciador_musicas)
        self.pontuacao2 = Pontuacao(offset_x=OFFSET_EQ2, superficie=self.exibir_superficie)
        self.previa2 = Previa(offset_x=OFFSET_EQ2, superficie=self.exibir_superficie)

        self.estado = ESTADO_JOGANDO
        self._tempo_pausa_ms = None
        self._pausa_solicitada = False
        self.gerenciador_musicas.retomar_musica()

        # Tempo de espera ate começar o jogo.
        agora = pygame.time.get_ticks()
        self.inicio_contagem_ms = agora
        self.inicio_partida_ms = agora + TEMPO_ESPERA_INICIO_JOGO

    def enviar_linha_ataque(self, equipe_atacante, quantidade=1):
        equipe_alvo = EQUIPE_2 if equipe_atacante == EQUIPE_1 else EQUIPE_1
        jogo_alvo = self.jogo2 if equipe_alvo == EQUIPE_2 else self.jogo1
        if not jogo_alvo or jogo_alvo.fim_de_jogo:
            return

        if self.rede and self.rede.conectado:
            self.rede.enviar({
                "tipo": "SOLICITAR_ATAQUE",
                "equipe": equipe_alvo,
                "quantidade": quantidade
            })
        else:
            for _ in range(quantidade):
                jogo_alvo.adicionar_linha_ataque(BURACOS_LINHA_ATAQUE_LOCAL)

    def atualiza_pontos_1(self, linhas, pontos, level):
        ''' Atualiza a pontuação atual da equipe 1 '''
        if self.pontuacao1:
            novas_linhas = linhas - self.pontuacao1.linhas
            if novas_linhas > 0:
                self.disparar_feedback_linhas(1, novas_linhas)
                if self.jogo1 and self.jogo1.sou_autoridade():
                    self.enviar_linha_ataque(EQUIPE_1, quantidade=1)
            self.pontuacao1.linhas = linhas
            self.pontuacao1.pontos = pontos
            self.pontuacao1.level = level

    def atualiza_pontos_2(self, linhas, pontos, level):
        ''' Atualiza a pontuação atual da equipe 2 '''
        if self.pontuacao2:
            novas_linhas = linhas - self.pontuacao2.linhas
            if novas_linhas > 0:
                self.disparar_feedback_linhas(2, novas_linhas)
                if self.jogo2 and self.jogo2.sou_autoridade():
                    self.enviar_linha_ataque(EQUIPE_2, quantidade=1)
            self.pontuacao2.linhas = linhas
            self.pontuacao2.pontos = pontos
            self.pontuacao2.level = level

    def _sacar_peca(self, lista):
        peca = lista.pop(0) if lista else choice(list(TETROMINOS.keys()))
        # Offline não há servidor para repor a fila, então repomos aqui
        if not self.rede.conectado:
            lista.append(choice(list(TETROMINOS.keys())))
        return peca

    def get_proximas_pecas_1(self):
        return self._sacar_peca(self.proximas_pecas1)

    def get_proximas_pecas_2(self):
        return self._sacar_peca(self.proximas_pecas2)

    def despachar_mensagem(self, msg):
        tipo = msg.get("tipo")

        if tipo == "RESULTADO_FINAL":
            arco_iris.desativar()
            self.gerenciador_musicas.retomar_musica()
            self._tempo_pausa_ms = None
            self._pausa_solicitada = False
            self.tela_fim.definir_resultado(
                msg.get("pontos_eq1", 0),
                msg.get("pontos_eq2", 0),
                msg.get("nome_eq1", self.nomes_exibicao[0]),
                msg.get("nome_eq2", self.nomes_exibicao[1]),
            )
            self.tela_fim.definir_ranking(msg.get("ranking", []))
            self.estado = ESTADO_FIM_DE_JOGO
            self._revanche_pedida = False
            return

        if tipo == "JOGO_PAUSADO":
            sou_autor = (msg.get("autor_id") == self.rede.id)
            self.pausar_jogo(sou_autor=sou_autor)
            return

        if tipo == "JOGO_DESPAUSADO":
            self.retomar_jogo()
            return

        if tipo == "ESPERA_REVANCHE":
            self.tela_fim.definir_espera_revanche(msg.get("confirmados", 0), msg.get("total", MAX_JOGADORES_MULTIPLAYER))
            return

        if tipo == "VOLTAR_INICIO_FORCADO":
            self.voltar_ao_menu()
            return

        if tipo == "TELA_NOMES":
            self.rede.papel = msg.get("papel")
            self.rede.id = msg.get("id")
            self.abrir_tela_nomes_2v2(
                self.rede.papel,
                msg.get("escolhe_nome_equipe", False),
                msg.get("total", 2),
            )
            return

        if tipo == "ESPERA_INICIO":
            self.tela_nomes.definir_espera_inicio(
                msg.get("confirmados", 0),
                msg.get("total", 2),
            )
            return

        if tipo == "INICIAR_JOGO":
            self._revanche_pedida = False
            if msg.get("nome_eq1") and msg.get("nome_eq2"):
                self.nomes_exibicao = [msg["nome_eq1"], msg["nome_eq2"]]
            self.iniciar_jogo(pecas_eq1=msg.get("pecas_eq1"), pecas_eq2=msg.get("pecas_eq2"))
            return

        if tipo == "EASTER_EGG":
            if self.estado != ESTADO_FIM_DE_JOGO:
                self.ativar_arco_iris(enviar_para_rede=False)
            return
        
        equipe = msg.get("equipe")

        if tipo == "NOVA_PECA":
            if equipe == EQUIPE_1:
                self.proximas_pecas1.append(msg.get("peca"))
            elif equipe == EQUIPE_2:
                self.proximas_pecas2.append(msg.get("peca"))
            return

        if self.estado == ESTADO_PAUSADO:
            return

        # ACAO / GRID_SYNC / FIM_JOGO vão para o tabuleiro da equipe correspondente
        jogo = {EQUIPE_1: self.jogo1, EQUIPE_2: self.jogo2}.get(equipe)
        if jogo:
            jogo.receber_mensagem(msg)

    def desenhar_cabecalhos(self):
        papel = self.rede.papel if (self.rede and self.rede.conectado) else None
        minha_equipe = None
        if papel:
            minha_equipe = EQUIPE_1 if papel.startswith(EQUIPE_1) else EQUIPE_2

        largura_bloco = LARGURA_JOGO + ESPACAMENTO + LARGURA_BARRA_LATERAL

        # Títulos centralizados no topo de cada tabuleiro
        for equipe, offset in ((EQUIPE_1, OFFSET_EQ1), (EQUIPE_2, OFFSET_EQ2)):
            numero = equipe[-1]
            if minha_equipe is None:
                texto, cor = f"EQUIPE {numero}", BRANCO
            elif equipe == minha_equipe:
                numero_minha_equipe = numero
                texto, cor = f"EQUIPE {numero} (SUA)", CIANO_NEON
            else:
                texto, cor = f"EQUIPE {numero} (ADVERSÁRIA)", COR_EQUIPE_ADVERSARIA

            surf = self.fonte_status.render(texto, True, cor)
            centro_x = ESPACAMENTO + offset + largura_bloco // 2
            self.exibir_superficie.blit(surf, surf.get_rect(center=(centro_x, ESPACAMENTO // 2)))

        # Função do jogador, na margem de baixo (antes ficava em cima, sobreposta aos títulos)
        if papel:
            funcao = NOMES_FUNCAO.get(papel.split('_')[-1], papel)
            texto_funcao = f"SUA FUNÇÃO: {funcao} DA EQUIPE {numero_minha_equipe}"
            cor_status = CIANO_NEON
        else:
            texto_funcao = TEXTO_FUNCAO_EQUIPES_OFFLINE
            cor_status = AMARELO_VIVO
        surf_status = self.fonte_status.render(texto_funcao, True, cor_status)
        self.exibir_superficie.blit(
            surf_status, surf_status.get_rect(center=(LARGURA_JANELA // 2, ALTURA_JANELA - ESPACAMENTO // 2)))

    def _obter_offset_janela(self):
        largura_janela, altura_janela = self.janela.get_size()
        return (
            (largura_janela - LARGURA_JANELA) // 2,
            (altura_janela - ALTURA_JANELA) // 2,
        )

    def obter_pos_mouse(self):
        x, y = pygame.mouse.get_pos()
        offset_x, offset_y = self._obter_offset_janela()
        return (x - offset_x, y - offset_y)

    def _traduzir_evento_mouse(self, event):
        if hasattr(event, 'pos'):
            offset_x, offset_y = self._obter_offset_janela()
            attrs = dict(event.dict)
            attrs['pos'] = (event.pos[0] - offset_x, event.pos[1] - offset_y)
            return pygame.event.Event(event.type, attrs)
        return event

    def executar(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    exit()

                evento_traduzido = self._traduzir_evento_mouse(event)
                if self.botao_mudo.tratar_evento(evento_traduzido):
                    continue
                if self.botao_pausa.tratar_evento(evento_traduzido):
                    continue

                if self.estado == ESTADO_MENU:
                    self.tela_inicial.tratar_evento(evento_traduzido)
                elif self.estado == ESTADO_NOMES:
                    self.tela_nomes.tratar_evento(evento_traduzido)
                elif self.estado == ESTADO_JOGANDO:
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                        self.solicitar_pausa()
                elif self.estado == ESTADO_PAUSADO:
                    self.tela_pausa.tratar_evento(evento_traduzido)
                elif self.estado == ESTADO_FIM_DE_JOGO:
                    self.tela_fim.tratar_evento(evento_traduzido)

            # Esvazia a fila de rede uma vez por quadro e despacha na ordem de chegada
            for msg in self.rede.coletar_mensagens():
                self.despachar_mensagem(msg)

            self.exibir_superficie.fill(COR_FUNDO)
            pygame.draw.rect(
                self.exibir_superficie,
                COR_SECUNDARIA_FUNDO,
                (0, ALTURA_JANELA // 2, LARGURA_JANELA, ALTURA_JANELA // 2)
            )

            # Detecta fim de jogo local (offline)
            if (self.estado == ESTADO_JOGANDO and not self.rede.conectado
                    and self.jogo1 and self.jogo2
                    and self.jogo1.fim_de_jogo and self.jogo2.fim_de_jogo):
                arco_iris.desativar()
                self.tela_fim.definir_resultado(
                    self.jogo1.pontos_atuais,
                    self.jogo2.pontos_atuais,
                    self.nomes_exibicao[0],
                    self.nomes_exibicao[1],
                )
                self.estado = ESTADO_FIM_DE_JOGO
                self._revanche_pedida = False
                
            if self.estado == ESTADO_MENU:
                self.tela_inicial.desenhar()
            
            elif self.estado == ESTADO_NOMES:
                self.tela_nomes.desenhar()
                
            elif self.estado == ESTADO_JOGANDO:
                self._desenhar_partida(pygame.time.get_ticks(), pausado=False)

            elif self.estado == ESTADO_PAUSADO:
                agora_pausa = self._tempo_pausa_ms if self._tempo_pausa_ms is not None else pygame.time.get_ticks()
                self._desenhar_partida(agora_pausa, pausado=True)
                self.tela_pausa.desenhar()

            elif self.estado == ESTADO_FIM_DE_JOGO:
                self.tela_fim.desenhar()

            self.botao_pausa.desenhar()
            self.botao_mudo.desenhar()

            largura_janela, altura_janela = self.janela.get_size()
            if (largura_janela, altura_janela) != (LARGURA_JANELA, ALTURA_JANELA):
                offset_x, offset_y = self._obter_offset_janela()
                self.janela.fill(COR_FUNDO_MAXIMIZADO)
                self.janela.blit(self.exibir_superficie, (offset_x, offset_y))
                pygame.draw.rect(
                    self.janela,
                    BRANCO,
                    (offset_x - BORDA_JANELA_MAXIMIZADA, offset_y - BORDA_JANELA_MAXIMIZADA,
                     LARGURA_JANELA + BORDA_JANELA_MAXIMIZADA * 2, ALTURA_JANELA + BORDA_JANELA_MAXIMIZADA * 2),
                    BORDA_JANELA_MAXIMIZADA
                )
            else:
                self.janela.blit(self.exibir_superficie, (0, 0))

            pygame.display.update()
            self.relogio.tick(FPS)

    def _carregar_fontes_countdown(self):
        caminho_fonte = os.path.join(PASTA_SRC_ABS, PASTA_GRAFICOS, ARQUIVO_FONTE_PADRAO)
        if os.path.exists(caminho_fonte):
            return (
                pygame.font.Font(caminho_fonte, TAMANHO_FONTE_EQUIPE_COUNTDOWN),
                pygame.font.Font(caminho_fonte, TAMANHO_FONTE_FUNCAO_COUNTDOWN),
            )
        return (
            pygame.font.Font(None, TAMANHO_FONTE_EQUIPE_COUNTDOWN + 8),
            pygame.font.Font(None, TAMANHO_FONTE_FUNCAO_COUNTDOWN + 8),
        )

    def _carregar_peca_t(self):
        caminho_t = os.path.join(PASTA_SRC_ABS, PASTA_GRAFICOS, f"T{EXTENSAO_IMAGEM_PECA}")
        if not os.path.exists(caminho_t):
            return None
        img = pygame.image.load(caminho_t).convert_alpha()
        largura = int(img.get_width() * ESCALA_PECA_COUNTDOWN)
        altura = int(img.get_height() * ESCALA_PECA_COUNTDOWN)
        return pygame.transform.smoothscale(img, (largura, altura))

    def exibir_contangem_inicio(self, agora):
        segudos_restantes = ((self.inicio_partida_ms - agora) // MS_POR_SEGUNDO) + 1
        fonte_contagem = pygame.font.Font(None, TAMANHO_FONTE_CONTAGEM)
        superficie_contagem = fonte_contagem.render(str(segudos_restantes), True, AMARELO)
        retangulo_contagem = superficie_contagem.get_rect(center=(LARGURA_JANELA // 2, ALTURA_JANELA // 2))

        self.exibir_superficie.blit(superficie_contagem, retangulo_contagem)

        if self.rede and self.rede.conectado and self.rede.papel:
            self.desenhar_painel_funcao_countdown(agora, retangulo_contagem.bottom, self.rede.papel)

    def desenhar_painel_funcao_countdown(self, agora, y_base_contagem, papel):
        centro_x = LARGURA_JANELA // 2
        rect_painel = pygame.Rect(0, y_base_contagem + MARGEM_TOPO_PAINEL_FUNCAO, LARGURA_PAINEL_FUNCAO, ALTURA_PAINEL_FUNCAO)
        rect_painel.centerx = centro_x

        rect_relevo = rect_painel.move(0, PROFUNDIDADE_PAINEL_FUNCAO)
        pygame.draw.rect(self.exibir_superficie, COR_RELEVO, rect_relevo, border_radius=RAIO_BORDA_PAINEL_FUNCAO)
        pygame.draw.rect(self.exibir_superficie, CINZA_BOTAO, rect_painel, border_radius=RAIO_BORDA_PAINEL_FUNCAO)
        pygame.draw.rect(self.exibir_superficie, CIANO_NEON, rect_painel, width=ESPESSURA_BORDA_PAINEL, border_radius=RAIO_BORDA_PAINEL_FUNCAO)

        indice_equipe = 0 if papel.startswith(EQUIPE_1) else 1
        nome_equipe = self.nomes_exibicao[indice_equipe]
        chave_funcao = papel.split('_')[-1]
        nome_funcao = NOMES_FUNCAO.get(chave_funcao, papel)
        texto_teclas = TECLAS_FUNCAO_COUNTDOWN.get(chave_funcao, "")

        surf_equipe = self.fonte_equipe_countdown.render(nome_equipe, True, CIANO_NEON)
        largura_max = rect_painel.width - 32
        if surf_equipe.get_width() > largura_max:
            escala = largura_max / surf_equipe.get_width()
            surf_equipe = pygame.transform.smoothscale(
                surf_equipe, (largura_max, max(1, int(surf_equipe.get_height() * escala)))
            )
        self.exibir_superficie.blit(surf_equipe, surf_equipe.get_rect(center=(centro_x, rect_painel.y + 38)))

        ''' Peça do tetris com animação ilustrando a função do jogador '''
        if self.imagem_peca_t is not None:
            passo = (max(0, agora - self.inicio_contagem_ms) // INTERVALO_ANIMACAO_FUNCAO_MS) % 4
            if papel.endswith("MOVIMENTO"):
                '''
                Se a função do jogador for movimentar, a peça move da esquerda pra direita continuamente
                '''
                deslocamento_x = (-DESLOCAMENTO_ANIMACAO_PECA, 0, DESLOCAMENTO_ANIMACAO_PECA, 0)[passo]
                img_peca = self.imagem_peca_t
            else:
                '''
                Se a função do jogador for rotacionar, a peça gira continuamente
                '''
                deslocamento_x = 0
                img_peca = pygame.transform.rotate(self.imagem_peca_t, -90 * passo)

            rect_peca = img_peca.get_rect(center=(centro_x + deslocamento_x, rect_painel.y + 116))
            self.exibir_superficie.blit(img_peca, rect_peca)

        ''' Indica a função do jogador '''
        surf_funcao = self.fonte_funcao_countdown.render(f"FUNÇÃO: {nome_funcao}", True, AMARELO_VIVO)
        self.exibir_superficie.blit(surf_funcao, surf_funcao.get_rect(center=(centro_x, rect_painel.y + 194)))

        ''' Indica as setas que o jogador usa pra sua função '''
        if texto_teclas:
            surf_teclas = self.fonte_teclas_countdown.render(texto_teclas, True, BRANCO)
            self.exibir_superficie.blit(surf_teclas, surf_teclas.get_rect(center=(centro_x, rect_painel.y + 228)))

    def pedir_revanche(self):
        if self._revanche_pedida:
            return
        if not self.rede.conectado:
            # Offline: reinicia direto
            self.iniciar_jogo()
            return
        self._revanche_pedida = True
        self.rede.enviar({"tipo": "PEDIR_REVANCHE", "id": self.rede.id})
        self.tela_fim.marcar_revanche_clicada()


    def _desenhar_partida(self, agora, pausado=False):
        self.desenhar_cabecalhos()

        if agora < self.inicio_partida_ms:
            self.exibir_contangem_inicio(agora)
        else:
            # Desenha Equipe 1 (Esquerda)
            self.jogo1.executar(pausado=pausado)
            self.pontuacao1.executar()
            self.previa1.executar(self.proximas_pecas1)

            # Desenha Equipe 2 (Direita)
            self.jogo2.executar(pausado=pausado)
            self.pontuacao2.executar()
            self.previa2.executar(self.proximas_pecas2)

            # Desenha os feedbacks flutuantes por cima de ambos os tabuleiros
            if pausado:
                self.feedback.desenhar(self.exibir_superficie)
            else:
                self.feedback.executar(self.exibir_superficie)

    def solicitar_pausa(self):
        if self.estado != ESTADO_JOGANDO:
            return
        if self.rede and self.rede.conectado:
            if not self._pausa_solicitada:
                self._pausa_solicitada = True
                self.rede.enviar({"tipo": "PAUSAR_JOGO", "id": self.rede.id})
        else:
            self.pausar_jogo(sou_autor=True)

    def solicitar_despausar(self):
        if self.estado != ESTADO_PAUSADO:
            return
        if self.rede and self.rede.conectado:
            self.rede.enviar({"tipo": "DESPAUSAR_JOGO", "id": self.rede.id})
        else:
            self.retomar_jogo()

    def pausar_jogo(self, sou_autor=True):
        if self.estado != ESTADO_JOGANDO:
            return
        self._pausa_solicitada = False
        self._tempo_pausa_ms = pygame.time.get_ticks()
        if self.jogo1:
            self.jogo1.pausar()
        if self.jogo2:
            self.jogo2.pausar()
        self.feedback.pausar()
        self.gerenciador_musicas.pausar_musica()
        self.tela_pausa.definir_autor(sou_autor)
        self.estado = ESTADO_PAUSADO

    def retomar_jogo(self):
        if self.estado != ESTADO_PAUSADO:
            return
        agora = pygame.time.get_ticks()
        if self._tempo_pausa_ms is not None:
            duracao_pausa = agora - self._tempo_pausa_ms
            self.inicio_contagem_ms += duracao_pausa
            self.inicio_partida_ms += duracao_pausa
            self._tempo_pausa_ms = None
        if self.jogo1:
            self.jogo1.retomar()
        if self.jogo2:
            self.jogo2.retomar()
        self.feedback.retomar()
        self.gerenciador_musicas.retomar_musica()
        try:
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
        except Exception:
            pass
        self.estado = ESTADO_JOGANDO

    def pedir_voltar_inicio(self):
        if self.rede.conectado:
            self.rede.enviar({"tipo": "VOLTAR_INICIO", "id": self.rede.id})
        # Offline: volta direto
        self.voltar_ao_menu()


    def voltar_ao_menu(self):
        arco_iris.desativar()
        self.gerenciador_musicas.retomar_musica()
        self.estado = ESTADO_MENU
        self._revanche_pedida = False
        self._tempo_pausa_ms = None
        self._pausa_solicitada = False
        self.tela_fim.cancelar_espera_revanche()
        self.rede.desconectar()   
        self.tela_inicial.status_conexao = "" 
        self.jogo1 = None
        self.jogo2 = None
        self.pontuacao1 = None
        self.pontuacao2 = None
        self.previa1 = None
        self.previa2 = None
        self.feedback.limpar()
        try:
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
        except Exception:
            pass

    def disparar_feedback_linhas(self, equipe_num, numero_linhas):
        texto, cor = FEEDBACK_LINHAS.get(numero_linhas, (f'+{numero_linhas} LINHAS!', AMARELO))
        posicao = CENTRO_JOGO_EQ1 if equipe_num == 1 else CENTRO_JOGO_EQ2
        self.feedback.criar_feedback(texto, posicao=posicao, cor=cor)

if __name__ == '__main__':
    main = Main()
    main.executar()
