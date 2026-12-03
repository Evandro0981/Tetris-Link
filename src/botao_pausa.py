from config.configuracoes import (
    ALTURA_BOTAO_PAUSA,
    ALTURA_JANELA,
    ESPACO_ENTRE_BOTOES_CANTO,
    ESPESSURA_BORDA_BOTAO_PAUSA,
    LARGURA_BOTAO_MUDO,
    LARGURA_BOTAO_PAUSA,
    LARGURA_JANELA,
    MARGEM_X_BOTAO_MUDO,
    MARGEM_Y_BOTAO_MUDO,
    RAIO_BORDA_BOTAO_PAUSA,
    TAMANHO_FONTE_BOTAO_PAUSA,
    TEXTO_BOTAO_PAUSA,
)
from config.cores import (
    BRANCO,
    CINZA_BOTAO,
    CINZA_BOTAO_DESABILITADO,
    CINZA_HOVER,
    CINZA_TEXTO_DESABILITADO,
    CINZA_TEXTO_INATIVO,
)
import pygame


class BotaoPausa:
    """Botão compacto ao lado do botão de mudo para pausar a partida em andamento."""

    def __init__(self, superficie, ao_pausar, pode_pausar, obter_pos_mouse=pygame.mouse.get_pos):
        self.superficie = superficie
        self.ao_pausar = ao_pausar
        self.pode_pausar = pode_pausar
        self.obter_pos_mouse = obter_pos_mouse

        x_mudo = LARGURA_JANELA - LARGURA_BOTAO_MUDO - MARGEM_X_BOTAO_MUDO
        self.rect = pygame.Rect(
            x_mudo - ESPACO_ENTRE_BOTOES_CANTO - LARGURA_BOTAO_PAUSA,
            ALTURA_JANELA - ALTURA_BOTAO_PAUSA - MARGEM_Y_BOTAO_MUDO,
            LARGURA_BOTAO_PAUSA,
            ALTURA_BOTAO_PAUSA,
        )
        self.fonte = pygame.font.Font(None, TAMANHO_FONTE_BOTAO_PAUSA)

    def tratar_evento(self, evento):
        """Pausa o jogo se o clique esquerdo ocorrer dentro do botão quando ativo."""
        if not self.pode_pausar():
            return False
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            if self.rect.collidepoint(evento.pos):
                self.ao_pausar()
                return True
        return False

    def _desenhar_icone_pausa(self, cor):
        x = self.rect.x + 12
        cy = self.rect.centery
        barra_esq = pygame.Rect(x, cy - 6, 4, 12)
        barra_dir = pygame.Rect(x + 7, cy - 6, 4, 12)
        pygame.draw.rect(self.superficie, cor, barra_esq, border_radius=1)
        pygame.draw.rect(self.superficie, cor, barra_dir, border_radius=1)

    def desenhar(self):
        """Desenha o botão de pausa na superfície do jogo."""
        ativo = self.pode_pausar()
        hover = ativo and self.rect.collidepoint(self.obter_pos_mouse())

        if not ativo:
            cor_fundo = CINZA_BOTAO_DESABILITADO
            cor_borda = CINZA_TEXTO_DESABILITADO
            cor_conteudo = CINZA_TEXTO_INATIVO
        else:
            cor_fundo = CINZA_HOVER if hover else CINZA_BOTAO
            cor_borda = BRANCO
            cor_conteudo = BRANCO

        pygame.draw.rect(self.superficie, cor_fundo, self.rect, border_radius=RAIO_BORDA_BOTAO_PAUSA)
        pygame.draw.rect(
            self.superficie,
            cor_borda,
            self.rect,
            width=ESPESSURA_BORDA_BOTAO_PAUSA,
            border_radius=RAIO_BORDA_BOTAO_PAUSA,
        )
        self._desenhar_icone_pausa(cor_conteudo)

        texto_surf = self.fonte.render(TEXTO_BOTAO_PAUSA, True, cor_conteudo)
        texto_rect = texto_surf.get_rect(midleft=(self.rect.x + 31, self.rect.centery + 1))
        self.superficie.blit(texto_surf, texto_rect)

