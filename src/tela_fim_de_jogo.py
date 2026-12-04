from config.configuracoes import *
from config.cores import *
import pygame

class TelaFimDeJogo:
    def __init__(self, superficie, ao_revanche, ao_voltar_inicio, obter_pos_mouse=pygame.mouse.get_pos):
        self.superficie = superficie
        self.ao_revanche = ao_revanche
        self.ao_voltar_inicio = ao_voltar_inicio
        self.obter_pos_mouse = obter_pos_mouse

        self.fonte_titulo = pygame.font.Font(None, TAMANHO_FONTE_TITULO_FIM)
        self.fonte_vencedor = pygame.font.Font(None, TAMANHO_FONTE_VENCEDOR_FIM)
        self.fonte_equipe = pygame.font.Font(None, TAMANHO_FONTE_EQUIPE_FIM)
        self.fonte_pontos = pygame.font.Font(None, TAMANHO_FONTE_PONTOS_FIM)
        self.fonte = pygame.font.Font(None, TAMANHO_FONTE_PADRAO_FIM)

        self.pontos = {'Equipe 1': 0, 'Equipe 2': 0}
        self.nomes = {'Equipe 1': 'Equipe 1', 'Equipe 2': 'Equipe 2'}
        self.vencedor = None
        self.ranking = []
        self.fonte_ranking = pygame.font.Font(None, 26)

        # Estado de espera da revanche
        self.aguardando_revanche = False
        # Trava o botão de revanche de um jogador específico
        self.ja_cliquei_revanche = False
        self.texto_espera = ""

        largura = self.superficie.get_width()
        largura_botao = LARGURA_BOTAO_FIM
        pos_x = (largura - largura_botao) // 2
        self.rect_botao_revanche = pygame.Rect(pos_x, Y_BOTAO_REVANCHE, largura_botao, ALTURA_BOTAO_FIM)
        self.rect_botao_voltar = pygame.Rect(pos_x, Y_BOTAO_VOLTAR, largura_botao, ALTURA_BOTAO_FIM)

        largura_cartao, altura_cartao, espaco = LARGURA_CARTAO_FIM, ALTURA_CARTAO_FIM, ESPACO_CARTOES_FIM
        x_inicial = (largura - (largura_cartao * 2 + espaco)) // 2
        self.rects_cartoes = {
            'Equipe 1': pygame.Rect(x_inicial, Y_CARTOES_FIM, largura_cartao, altura_cartao),
            'Equipe 2': pygame.Rect(x_inicial + largura_cartao + espaco, Y_CARTOES_FIM, largura_cartao, altura_cartao),
        }

    # ------------------------------------------------------------------
    # Chamado pelo Main quando chega RESULTADO_FINAL do servidor
    # ------------------------------------------------------------------
    def definir_resultado(self, pontos_equipe_1, pontos_equipe_2, nome_equipe_1='Equipe 1', nome_equipe_2='Equipe 2'):
        self.pontos = {'Equipe 1': pontos_equipe_1, 'Equipe 2': pontos_equipe_2}
        self.nomes = {
            'Equipe 1': nome_equipe_1 or 'Equipe 1',
            'Equipe 2': nome_equipe_2 or 'Equipe 2',
        }
        if pontos_equipe_1 > pontos_equipe_2:
            self.vencedor = 'Equipe 1'
        elif pontos_equipe_2 > pontos_equipe_1:
            self.vencedor = 'Equipe 2'
        else:
            self.vencedor = None
        self.ranking = []
        self.aguardando_revanche = False
        # Trava o botão de revanche de um jogador específico
        self.ja_cliquei_revanche = False
        self.texto_espera = ""

    def definir_ranking(self, ranking):
        self.ranking = ranking or []

    def desenhar_ranking(self):
        if not self.ranking:
            return
        x = self.superficie.get_width() - LARGURA_PAINEL_RANKING - 30
        y = Y_CARTOES_FIM

        titulo = self.fonte.render(TEXTO_RANKING, True, DOURADO)
        self.superficie.blit(titulo, (x, y))
        y += 40

        for posicao, item in enumerate(self.ranking, start=1):
            cor = AMARELO_VIVO if item.get("atual") else CINZA_CLARO
            nome = str(item.get("nome", ""))[:14]
            pontos = str(item.get("pontos", 0))
            texto_nome = self.fonte_ranking.render(f"{posicao}. {nome}", True, cor)
            texto_pontos = self.fonte_ranking.render(pontos, True, cor)
            self.superficie.blit(texto_nome, (x, y))
            self.superficie.blit(texto_pontos, (x + LARGURA_PAINEL_RANKING - texto_pontos.get_width(), y))
            y += ESPACO_LINHA_RANKING

    # ------------------------------------------------------------------
    # Chamado pelo Main quando o servidor avisa que alguém clicou revanche
    # ------------------------------------------------------------------
    def definir_espera_revanche(self, quantidade_confirmados, total):
        # self.aguardando_revanche = True
        self.texto_espera = f"Aguardando jogadores... ({quantidade_confirmados}/{total})"

    def marcar_revanche_clicada(self):
        """Chamado só no cliente que clicou: trava o botão dele."""
        self.ja_cliquei_revanche = True

    def cancelar_espera_revanche(self):
        self.aguardando_revanche = False
        self.texto_espera = ""

    # ------------------------------------------------------------------
    def tratar_evento(self, evento):
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            if not self.ja_cliquei_revanche and self.rect_botao_revanche.collidepoint(evento.pos):
                self.ao_revanche()
            elif self.rect_botao_voltar.collidepoint(evento.pos):
                self.ao_voltar_inicio()
        elif evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_RETURN and not self.ja_cliquei_revanche:
                self.ao_revanche()
            elif evento.key == pygame.K_ESCAPE:
                self.ao_voltar_inicio()

    def desenhar_texto_centralizado(self, texto, fonte, cor, centro):
        s = fonte.render(texto, True, cor)
        self.superficie.blit(s, s.get_rect(center=centro))

    def desenhar_texto_ajustado(self, texto, fonte, cor, centro, largura_max):
        s = fonte.render(texto, True, cor)
        if s.get_width() > largura_max and s.get_width() > 0:
            escala = largura_max / s.get_width()
            nova_altura = max(1, int(s.get_height() * escala))
            s = pygame.transform.smoothscale(s, (largura_max, nova_altura))
        self.superficie.blit(s, s.get_rect(center=centro))

    def desenhar_botao(self, rect, texto, ativo=True):
        if not ativo:
            cor = CINZA_BOTAO_DESABILITADO
            cor_texto = CINZA_TEXTO_DESABILITADO
        else:
            cor = CINZA_HOVER if rect.collidepoint(self.obter_pos_mouse()) else CINZA_BOTAO
            cor_texto = BRANCO
        pygame.draw.rect(self.superficie, cor, rect)
        pygame.draw.rect(self.superficie, BRANCO, rect, ESPESSURA_BORDA_BOTAO)
        self.desenhar_texto_centralizado(texto, self.fonte, cor_texto, rect.center)

    def desenhar(self):
        centro_x = self.superficie.get_width() // 2

        self.desenhar_texto_centralizado(TEXTO_FIM_JOGO, self.fonte_titulo, BRANCO, (centro_x, 150))
        if self.vencedor:
            nome_vencedor = self.nomes.get(self.vencedor, self.vencedor)
            self.desenhar_texto_centralizado(f'{nome_vencedor} venceu!', self.fonte_vencedor, DOURADO, (centro_x, 215))
        else:
            self.desenhar_texto_centralizado(TEXTO_EMPATE, self.fonte_vencedor, DOURADO, (centro_x, 215))

        for chave, rect in self.rects_cartoes.items():
            eh_vencedor = (chave == self.vencedor)
            nome_exibicao = self.nomes.get(chave, chave)
            pygame.draw.rect(self.superficie, COR_FUNDO, rect)
            pygame.draw.rect(self.superficie, DOURADO if eh_vencedor else BRANCO,
                             rect, ESPESSURA_BORDA_CARTAO_VENCEDOR if eh_vencedor else ESPESSURA_BORDA_CARTAO_NORMAL,
                             RAIO_BORDA_CARTAO_FIM)
            self.desenhar_texto_ajustado(nome_exibicao, self.fonte_equipe, BRANCO, (rect.centerx, rect.y + 45), rect.width - 20)
            self.desenhar_texto_centralizado(str(self.pontos[chave]), self.fonte_pontos,
                                             DOURADO if eh_vencedor else BRANCO, (rect.centerx, rect.y + 105))
            self.desenhar_texto_centralizado(TEXTO_PONTOS_SUFFIX, self.fonte, CINZA_CLARO, (rect.centerx, rect.y + 150))

        # Botão de revanche desabilitado SÓ se EU já cliquei
        self.desenhar_botao(self.rect_botao_revanche, TEXTO_BOTAO_REVANCHE,
                            ativo=not self.ja_cliquei_revanche)
        self.desenhar_botao(self.rect_botao_voltar, TEXTO_BOTAO_VOLTAR_INICIO, ativo=True)

        # Contador visível para TODOS enquanto a espera estiver em andamento
        if self.texto_espera:
            s = self.fonte.render(self.texto_espera, True, AMARELO_VIVO)
            self.superficie.blit(s, s.get_rect(center=(centro_x, Y_TEXTO_ESPERA_FIM)))
        self.desenhar_ranking()
