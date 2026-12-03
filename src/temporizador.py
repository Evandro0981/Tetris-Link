import pygame

class Temporizador:
     def __init__(self, duracao, repetitivo = False, func = None):
          self.repetitivo = repetitivo
          self.func = func
          self.duracao = duracao
          
          self.tempo_inicial = 0
          self.ativo = False
          self.tempo_pausa = None
          
     def ativar(self):
          self.ativo = True
          self.tempo_inicial = pygame.time.get_ticks()
          self.tempo_pausa = None
     
     def desativar(self):
          self.ativo = False
          self.tempo_inicial = 0
          self.tempo_pausa = None

     def pausar(self):
          """Congela o andamento do temporizador enquanto o jogo estiver pausado."""
          if self.ativo and self.tempo_pausa is None:
               self.tempo_pausa = pygame.time.get_ticks()

     def retomar(self):
          """Desloca o marco inicial pelo tempo pausado para retomar do ponto exato."""
          if self.ativo and self.tempo_pausa is not None:
               duracao_pausa = pygame.time.get_ticks() - self.tempo_pausa
               self.tempo_inicial += duracao_pausa
               self.tempo_pausa = None
     
     def atualizar(self):
          if self.tempo_pausa is not None:
               return
          tempo_atual = pygame.time.get_ticks()
          if tempo_atual - self.tempo_inicial >= self.duracao and self.ativo:
               
               if self.func and self.tempo_inicial != 0:
                    self.func()
               
               self.desativar()
               
               if self.repetitivo:
                    self.ativar()
               