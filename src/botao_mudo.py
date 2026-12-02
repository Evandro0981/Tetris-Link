from config.configuracoes import (
    ALTURA_BOTAO_MUDO,
    ALTURA_JANELA,
    ESPESSURA_BORDA_BOTAO_MUDO,
    LARGURA_BOTAO_MUDO,
    LARGURA_JANELA,
    MARGEM_X_BOTAO_MUDO,
    MARGEM_Y_BOTAO_MUDO,
    RAIO_BORDA_BOTAO_MUDO,
    TAMANHO_FONTE_BOTAO_MUDO,
    TEXTO_BOTAO_MUDO,
    TEXTO_BOTAO_SOM,
)
from config.cores import BRANCO, CINZA_BOTAO, CINZA_HOVER, VERMELHO
import pygame


class BotaoMudo:
    """Botão compacto no canto inferior direito para mutar ou reativar o áudio a qualquer momento."""

    def __init__(self, superficie, ao_alternar, esta_mutado, obter_pos_mouse=pygame.mouse.get_pos):
        self.superficie = superficie
        self.ao_alternar = ao_alternar
        self.esta_mutado = esta_mutado
        self.obter_pos_mouse = obter_pos_mouse

        largura, altura = LARGURA_BOTAO_MUDO, ALTURA_BOTAO_MUDO
        self.rect = pygame.Rect(
            LARGURA_JANELA - largura - MARGEM_X_BOTAO_MUDO,
            ALTURA_JANELA - altura - MARGEM_Y_BOTAO_MUDO,
            largura,
            altura,
        )
        self.fonte = pygame.font.Font(None, TAMANHO_FONTE_BOTAO_MUDO)

    def tratar_evento(self, evento):
        """Alterna o mudo se o clique esquerdo ocorrer dentro do botão."""
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            if self.rect.collidepoint(evento.pos):
                self.ao_alternar()
                return True
        return False

    def _desenhar_icone_alto_falante(self, mutado):
        x = self.rect.x + 12
        cy = self.rect.centery
        cor_icone = VERMELHO if mutado else BRANCO

        caixa = pygame.Rect(x, cy - 3, 4, 6)
        cone = [(x + 4, cy - 3), (x + 9, cy - 7), (x + 9, cy + 7), (x + 4, cy + 3)]
        pygame.draw.rect(self.superficie, cor_icone, caixa)
        pygame.draw.polygon(self.superficie, cor_icone, cone)

        if mutado:
            pygame.draw.line(self.superficie, VERMELHO, (x - 1, cy - 7), (x + 13, cy + 7), 2)
        else:
            pygame.draw.arc(self.superficie, BRANCO, (x + 9, cy - 5, 6, 10), -0.9, 0.9, 2)

    def desenhar(self):
        """Desenha o botão de mudo na superfície do jogo."""
        mutado = self.esta_mutado()
        hover = self.rect.collidepoint(self.obter_pos_mouse())

        cor_fundo = CINZA_HOVER if hover else CINZA_BOTAO
        cor_borda = VERMELHO if mutado else BRANCO
        cor_texto = VERMELHO if mutado else BRANCO
        rotulo = TEXTO_BOTAO_MUDO if mutado else TEXTO_BOTAO_SOM

        pygame.draw.rect(self.superficie, cor_fundo, self.rect, border_radius=RAIO_BORDA_BOTAO_MUDO)
        pygame.draw.rect(self.superficie, cor_borda, self.rect, width=ESPESSURA_BORDA_BOTAO_MUDO, border_radius=RAIO_BORDA_BOTAO_MUDO)
        self._desenhar_icone_alto_falante(mutado)

        texto_surf = self.fonte.render(rotulo, True, cor_texto)
        texto_rect = texto_surf.get_rect(midleft=(self.rect.x + 32, self.rect.centery + 1))
        self.superficie.blit(texto_surf, texto_rect)
