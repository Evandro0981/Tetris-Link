'''
    feedback_texto.py
    Sistema de feedback de texto flutuante para o jogo Tetris multiplayer.
    Exibe textos no centro do tabuleiro de cada equipe que sobem suavemente e desaparecem.
'''

from config.configuracoes import *
from config.cores import *
from os import path
import pygame

def carregar_fonte(tamanho):
    '''Carrega a fonte do jogo, sem dar erros se for executado numa pasta diferente'''
    caminhos_possiveis = [
        path.join(PASTA_GRAFICOS, ARQUIVO_FONTE_PADRAO),
        path.join(PASTA_SRC, PASTA_GRAFICOS, ARQUIVO_FONTE_PADRAO),
        path.join(path.dirname(__file__), PASTA_GRAFICOS, ARQUIVO_FONTE_PADRAO)
    ]
    
    for caminho in caminhos_possiveis:
        if path.exists(caminho):
            try:
                return pygame.font.Font(caminho, tamanho)
            except Exception:
                pass
    return pygame.font.Font(None, tamanho)


class MensagemFeedback:
    def __init__(self, texto, posicao, cor=AMARELO, tamanho=TAMANHO_FONTE_FEEDBACK_PADRAO, duracao=DURACAO_FEEDBACK_MS, distancia_subida=DISTANCIA_SUBIDA_FEEDBACK, fonte=None):
        self.texto = texto
        self.cor = cor
        self.duracao = duracao
        self.distancia_subida = distancia_subida
        self.tempo_inicio = pygame.time.get_ticks()
        self.tempo_pausa = None
        self.finalizado = False

        self.fonte = fonte if fonte else carregar_fonte(tamanho)
        self.pos_x = posicao[0]
        self.pos_y = posicao[1]

    def pausar(self):
        """Congela a animação do feedback no instante da pausa."""
        if self.tempo_pausa is None:
            self.tempo_pausa = pygame.time.get_ticks()

    def retomar(self):
        """Compensa o tempo em que a animação permaneceu pausada."""
        if self.tempo_pausa is not None:
            self.tempo_inicio += pygame.time.get_ticks() - self.tempo_pausa
            self.tempo_pausa = None

    def atualizar(self):
        if self.tempo_pausa is not None:
            return
        tempo_decorrido = pygame.time.get_ticks() - self.tempo_inicio
        if tempo_decorrido >= self.duracao:
            self.finalizado = True

    def desenhar(self, superficie):
        if self.finalizado:
            return

        agora = self.tempo_pausa if self.tempo_pausa is not None else pygame.time.get_ticks()
        tempo_decorrido = agora - self.tempo_inicio
        progresso = min(1.0, max(0.0, tempo_decorrido / self.duracao))

        # Efeito de subida com desaceleração (ease-out)
        fator_subida = 1.0 - (1.0 - progresso) ** 2
        y_atual = self.pos_y - (fator_subida * self.distancia_subida)

        # Fade-out nos últimos 45% do tempo
        if progresso < LIMIAR_FADE_FEEDBACK:
            alpha = ALFA_MAXIMO
        else:
            alpha = int(ALFA_MAXIMO * (1.0 - (progresso - LIMIAR_FADE_FEEDBACK) / (1.0 - LIMIAR_FADE_FEEDBACK)))
        alpha = max(0, min(ALFA_MAXIMO, alpha))

        if alpha <= 0:
            return

        # Sombra para destacar dos blocos coloridos do tabuleiro
        surf_sombra = self.fonte.render(self.texto, True, PRETO)
        surf_sombra.set_alpha(int(alpha * FATOR_ALFA_SOMBRA))
        rect_sombra = surf_sombra.get_rect(center=(int(self.pos_x) + DESLOCAMENTO_SOMBRA_FEEDBACK, int(y_atual) + DESLOCAMENTO_SOMBRA_FEEDBACK))
        superficie.blit(surf_sombra, rect_sombra)

        # Texto principal
        surf_texto = self.fonte.render(self.texto, True, self.cor)
        surf_texto.set_alpha(alpha)
        rect_texto = surf_texto.get_rect(center=(int(self.pos_x), int(y_atual)))
        superficie.blit(surf_texto, rect_texto)


class FeedbackTexto:
    def __init__(self, tamanho_padrao=TAMANHO_FONTE_FEEDBACK_PADRAO):
        self.tamanho_padrao = tamanho_padrao
        self.fonte = carregar_fonte(tamanho_padrao)
        self.mensagens = []

    def criar_feedback(self, texto, posicao, cor=AMARELO, duracao=DURACAO_FEEDBACK_MS, distancia_subida=DISTANCIA_SUBIDA_FEEDBACK, tamanho=None):
        fonte_usar = self.fonte if (tamanho is None or tamanho == self.tamanho_padrao) else carregar_fonte(tamanho)
        msg = MensagemFeedback(
            texto=texto,
            posicao=posicao,
            cor=cor,
            duracao=duracao,
            distancia_subida=distancia_subida,
            fonte=fonte_usar
        )
        self.mensagens.append(msg)
        return msg

    def atualizar(self):
        for msg in self.mensagens:
            msg.atualizar()
        self.mensagens = [m for m in self.mensagens if not m.finalizado]

    def desenhar(self, superficie):
        for msg in self.mensagens:
            msg.desenhar(superficie)

    def executar(self, superficie):
        self.atualizar()
        self.desenhar(superficie)

    def pausar(self):
        for msg in self.mensagens:
            msg.pausar()

    def retomar(self):
        for msg in self.mensagens:
            msg.retomar()

    def limpar(self):
        self.mensagens.clear()