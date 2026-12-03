'''
    easter_egg.py
    Easter egg do Konami Code: ao digitar a sequência na tela inicial, todos os
    blocos do jogo passam a mudar de cor continuamente (arco-íris) até o fim da partida.

    Este módulo tem duas partes independentes:
        - DetectorKonami: reconhece a sequência de teclas (não sabe nada de rede ou de jogo);
        - ModoArcoIris: guarda se o efeito está ligado e calcula as cores.
'''

from collections import deque

import pygame

from config.configuracoes import (
    DEFASAGEM_MATIZ_ARCO_IRIS,
    SEQUENCIA_KONAMI,
    VELOCIDADE_MATIZ_ARCO_IRIS,
)


class DetectorKonami:
    """Acompanha as teclas digitadas e avisa quando a sequência do Konami Code é completada."""

    def __init__(self, sequencia=SEQUENCIA_KONAMI):
        self.sequencia = tuple(sequencia)
        # Guarda só as últimas N teclas, onde N é o tamanho da sequência
        self.historico = deque(maxlen=len(self.sequencia))

    def registrar_tecla(self, tecla):
        """Registra a tecla e retorna True se as últimas teclas formam a sequência completa."""
        self.historico.append(tecla)

        if tuple(self.historico) == self.sequencia:
            self.historico.clear()
            return True
        return False

    def reiniciar(self):
        """Esquece as teclas digitadas até agora."""
        self.historico.clear()


class ModoArcoIris:
    """Estado compartilhado do easter egg: enquanto ativo, os blocos mudam de cor com o tempo."""

    def __init__(self):
        self.ativo = False

    def ativar(self):
        self.ativo = True

    def desativar(self):
        self.ativo = False

    def cor(self, posicao_x, posicao_y):
        """Cor do arco-íris para uma célula: varia com o tempo e com a posição no tabuleiro."""
        matiz = (
            pygame.time.get_ticks() * VELOCIDADE_MATIZ_ARCO_IRIS
            + (posicao_x + posicao_y) * DEFASAGEM_MATIZ_ARCO_IRIS
        )
        cor = pygame.Color(0)
        cor.hsva = (matiz % 360, 100, 100, 100)
        return cor

    def cor_do_tempo(self):
        """Cor do arco-íris que depende só do tempo (usada em textos)."""
        return self.cor(0, 0)


# Instância única, compartilhada por todos os módulos que importarem este arquivo
arco_iris = ModoArcoIris()