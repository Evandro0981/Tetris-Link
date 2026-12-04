from config.configuracoes import *
from os import path

class Pontuacao:
     def __init__(self, offset_x=0, superficie=None):
          self.superficie = pygame.Surface((LARGURA_BARRA_LATERAL, ALTURA_JOGO * FRACAO_ALTURA_PONTUACAO - ESPACAMENTO))
          
          # Posiciona a caixa de pontuação abaixo da prévia da respectiva equipe
          pos_x = offset_x + ESPACAMENTO + LARGURA_JOGO + ESPACAMENTO
          pos_y = ESPACAMENTO + (ALTURA_JOGO * FRACAO_ALTURA_PREVIA)
          self.rect = self.superficie.get_rect(topleft = (pos_x, pos_y))
          
          self.mostrar_superficie = superficie or pygame.display.get_surface()
          self.fonte = pygame.font.Font(path.join(path.dirname(__file__), PASTA_GRAFICOS, ARQUIVO_FONTE_PADRAO), TAMANHO_FONTE_PONTUACAO)
          self.incrementa_altura = self.superficie.get_height() / QUANTIDADE_ITENS_PONTUACAO

          self.pontos = 0
          self.level = 1
          self.linhas = 0

     def exibe_texto(self, posicao, texto):
          superficie_texto = self.fonte.render(f'{texto[0]}: {texto[1]}', True, BRANCO)
          area_texto = superficie_texto.get_rect(center = posicao)
          self.superficie.blit(superficie_texto, area_texto)
          
     def executar(self):
          self.superficie.fill(COR_FUNDO)
          for index, texto in enumerate([('Pontos', self.pontos), ('Level', self.level), ('Linhas', self.linhas)]):
               x = self.superficie.get_width() / 2
               y = self.incrementa_altura / 2 + index * self.incrementa_altura
               self.exibe_texto((x, y), texto)

          self.mostrar_superficie.blit(self.superficie, self.rect)
          pygame.draw.rect(self.mostrar_superficie, LINHA_COR, self.rect, ESPESSURA_BORDA_PAINEL, RAIO_BORDA_PAINEL)