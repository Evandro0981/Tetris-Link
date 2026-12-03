from os import path
import pygame

from config.configuracoes import (
    ALFA_OVERLAY_PAUSA,
    ALTURA_BOTAO_PAUSA_TELA,
    ALTURA_CARD_PAUSA,
    ARQUIVO_FONTE_PADRAO,
    DESLOCAMENTO_BOTAO_PRESSIONADO,
    ESPACO_BOTOES_PAUSA_TELA,
    ESPESSURA_BORDA_BOTAO,
    LARGURA_BOTAO_PAUSA_TELA,
    LARGURA_CARD_PAUSA,
    PASTA_GRAFICOS,
    PASTA_SRC,
    PROFUNDIDADE_BOTAO_3D,
    PROFUNDIDADE_CARD_TUTORIAL,
    RAIO_BORDA_BOTAO,
    RAIO_BORDA_CARD_TUTORIAL,
    TAMANHO_FONTE_BOTAO_PAUSA_TELA,
    TAMANHO_FONTE_SUBTITULO_PAUSA,
    TAMANHO_FONTE_TITULO_PAUSA,
    TEXTO_BOTAO_CONTINUAR,
    TEXTO_BOTAO_VOLTAR_INICIO,
    TEXTO_ESPERA_PAUSA,
    TEXTO_SUBTITULO_PAUSA_AUTOR,
    TEXTO_TITULO_PAUSA,
)
from config.cores import (
    AMARELO_VIVO,
    BRANCO,
    CINZA_BOTAO,
    CINZA_HOVER,
    COR_GRADE,
    COR_RELEVO,
    DOURADO,
    LINHA_COR,
    PRETO,
)


def _carregar_fonte(tamanho, fallback):
    candidatos = [
        path.join(PASTA_GRAFICOS, ARQUIVO_FONTE_PADRAO),
        path.join(PASTA_SRC, PASTA_GRAFICOS, ARQUIVO_FONTE_PADRAO),
        path.join(path.dirname(__file__), PASTA_GRAFICOS, ARQUIVO_FONTE_PADRAO),
    ]
    caminho = next((c for c in candidatos if path.exists(c)), None)
    if caminho:
        try:
            return pygame.font.Font(caminho, tamanho)
        except Exception:
            pass
    return pygame.font.Font(None, fallback)


class TelaPausa:
    """Tela exibida enquanto a partida está pausada.

    O jogador que pausou vê os botões de continuar o jogo e voltar à tela inicial;
    os demais jogadores veem uma mensagem indicando que aguardam a escolha.
    """

    def __init__(self, superficie, ao_continuar, ao_voltar_inicio, obter_pos_mouse=pygame.mouse.get_pos):
        self.superficie = superficie
        self.ao_continuar = ao_continuar
        self.ao_voltar_inicio = ao_voltar_inicio
        self.obter_pos_mouse = obter_pos_mouse
        self.sou_autor = True

        self.fonte_titulo = _carregar_fonte(TAMANHO_FONTE_TITULO_PAUSA, 52)
        self.fonte_subtitulo = _carregar_fonte(TAMANHO_FONTE_SUBTITULO_PAUSA, 28)
        self.fonte_botao = _carregar_fonte(TAMANHO_FONTE_BOTAO_PAUSA_TELA, 26)

        largura_tela = self.superficie.get_width()
        altura_tela = self.superficie.get_height()

        self.overlay = pygame.Surface((largura_tela, altura_tela), pygame.SRCALPHA)
        self.overlay.fill((*PRETO, ALFA_OVERLAY_PAUSA))

        self.rect_card = pygame.Rect(
            (largura_tela - LARGURA_CARD_PAUSA) // 2,
            (altura_tela - ALTURA_CARD_PAUSA) // 2,
            LARGURA_CARD_PAUSA,
            ALTURA_CARD_PAUSA,
        )

        x_botao = self.rect_card.centerx - LARGURA_BOTAO_PAUSA_TELA // 2
        y_continuar = self.rect_card.y + 150
        self.rect_botao_continuar = pygame.Rect(
            x_botao,
            y_continuar,
            LARGURA_BOTAO_PAUSA_TELA,
            ALTURA_BOTAO_PAUSA_TELA,
        )
        self.rect_botao_voltar = pygame.Rect(
            x_botao,
            y_continuar + ALTURA_BOTAO_PAUSA_TELA + ESPACO_BOTOES_PAUSA_TELA,
            LARGURA_BOTAO_PAUSA_TELA,
            ALTURA_BOTAO_PAUSA_TELA,
        )

    def definir_autor(self, sou_autor):
        """Define se o jogador local é quem pausou a partida."""
        self.sou_autor = bool(sou_autor)

    def _restaurar_cursor(self):
        try:
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
        except Exception:
            pass

    def tratar_evento(self, evento):
        """Processa cliques e teclas apenas para quem pausou o jogo."""
        if not self.sou_autor:
            return False

        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            if self.rect_botao_continuar.collidepoint(evento.pos):
                self._restaurar_cursor()
                self.ao_continuar()
                return True
            if self.rect_botao_voltar.collidepoint(evento.pos):
                self._restaurar_cursor()
                self.ao_voltar_inicio()
                return True

        elif evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
            self._restaurar_cursor()
            self.ao_continuar()
            return True

        return False

    def _desenhar_botao_3d(self, rect, texto):
        pos_mouse = self.obter_pos_mouse()
        hover = rect.collidepoint(pos_mouse)
        pressionado = hover and pygame.mouse.get_pressed()[0]

        deslocamento = DESLOCAMENTO_BOTAO_PRESSIONADO if pressionado else 0
        cor_fundo = CINZA_HOVER if hover else CINZA_BOTAO

        rect_relevo = rect.move(0, PROFUNDIDADE_BOTAO_3D)
        pygame.draw.rect(self.superficie, COR_RELEVO, rect_relevo, border_radius=RAIO_BORDA_BOTAO)

        rect_face = rect.move(0, deslocamento)
        pygame.draw.rect(self.superficie, cor_fundo, rect_face, border_radius=RAIO_BORDA_BOTAO)
        pygame.draw.rect(
            self.superficie,
            BRANCO,
            rect_face,
            width=ESPESSURA_BORDA_BOTAO,
            border_radius=RAIO_BORDA_BOTAO,
        )

        surf_texto = self.fonte_botao.render(texto, True, BRANCO)
        self.superficie.blit(surf_texto, surf_texto.get_rect(center=rect_face.center))
        return hover

    def desenhar(self):
        """Desenha a sobreposição de pausa e o painel central."""
        self.superficie.blit(self.overlay, (0, 0))

        card = self.rect_card
        relevo = card.move(0, PROFUNDIDADE_CARD_TUTORIAL)
        pygame.draw.rect(self.superficie, COR_RELEVO, relevo, border_radius=RAIO_BORDA_CARD_TUTORIAL)
        pygame.draw.rect(self.superficie, CINZA_BOTAO, card, border_radius=RAIO_BORDA_CARD_TUTORIAL)
        pygame.draw.rect(
            self.superficie,
            BRANCO,
            card,
            width=ESPESSURA_BORDA_BOTAO,
            border_radius=RAIO_BORDA_CARD_TUTORIAL,
        )

        centro_x = card.centerx
        surf_titulo = self.fonte_titulo.render(TEXTO_TITULO_PAUSA, True, DOURADO)
        self.superficie.blit(surf_titulo, surf_titulo.get_rect(center=(centro_x, card.y + 56)))

        pygame.draw.line(
            self.superficie,
            COR_GRADE,
            (card.x + 36, card.y + 96),
            (card.right - 36, card.y + 96),
            2,
        )

        hover_continuar = False
        hover_voltar = False

        if self.sou_autor:
            surf_sub = self.fonte_subtitulo.render(TEXTO_SUBTITULO_PAUSA_AUTOR, True, LINHA_COR)
            self.superficie.blit(surf_sub, surf_sub.get_rect(center=(centro_x, card.y + 122)))

            hover_continuar = self._desenhar_botao_3d(self.rect_botao_continuar, TEXTO_BOTAO_CONTINUAR)
            hover_voltar = self._desenhar_botao_3d(self.rect_botao_voltar, TEXTO_BOTAO_VOLTAR_INICIO)
        else:
            surf_espera = self.fonte_subtitulo.render(TEXTO_ESPERA_PAUSA, True, AMARELO_VIVO)
            self.superficie.blit(surf_espera, surf_espera.get_rect(center=(centro_x, card.y + 215)))

        try:
            if hover_continuar or hover_voltar:
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
            else:
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
        except Exception:
            pass

