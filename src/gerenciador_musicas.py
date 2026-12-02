from os import path
import pygame

from config.audios import (
    LOOPS_INFINITO,
    MUSICAS,
    PATH_MUSICAS,
    TIPO_EFEITO,
    TIPO_MUSICA,
    VOLUME_MUDO,
    VOLUME_PADRAO,
)


class GerenciadorMusicas:
    """Gerencia o carregamento e a reprodução das músicas e efeitos sonoros do jogo."""

    def __init__(self, musicas=None, pasta_musicas=PATH_MUSICAS):
        """Inicializa o mixer, atribui as músicas configuradas e carrega os efeitos."""
        if not pygame.mixer.get_init():
            pygame.mixer.init()

        self.pasta_musicas = pasta_musicas
        self.musicas = musicas if musicas is not None else MUSICAS
        self._trilhas = {}
        self._efeitos = {}
        self._musica_atual = None
        self._mutado = False

        self._carregar_musicas()

    def _resolver_caminho(self, arquivo):
        caminhos = [
            path.join(self.pasta_musicas, arquivo),
            path.join(path.dirname(__file__), self.pasta_musicas, arquivo),
        ]
        for caminho in caminhos:
            if path.exists(caminho):
                return caminho
        return caminhos[0]

    def _carregar_musicas(self):
        for nome, dados in self.musicas.items():
            if isinstance(dados, str):
                arquivo = dados
                volume = VOLUME_PADRAO
                tipo = TIPO_EFEITO
            else:
                arquivo = dados["arquivo"]
                volume = dados.get("volume", VOLUME_PADRAO)
                tipo = dados.get("tipo", TIPO_EFEITO)

            caminho = self._resolver_caminho(arquivo)

            if tipo == TIPO_MUSICA:
                self._trilhas[nome] = {
                    "caminho": caminho,
                    "volume": volume,
                }
            else:
                som = pygame.mixer.Sound(caminho)
                som.set_volume(VOLUME_MUDO if self._mutado else volume)
                self._efeitos[nome] = {
                    "som": som,
                    "volume": volume,
                }

    def tocar(self, nome, loops=LOOPS_INFINITO):
        """Reproduz uma música de fundo ou efeito sonoro pelo nome configurado."""
        if nome in self._trilhas:
            self.tocar_musica(nome, loops=loops)
            return
        if nome in self._efeitos:
            self.tocar_efeito(nome)
            return
        raise KeyError(f"Música ou efeito '{nome}' não encontrado.")

    def tocar_musica(self, nome, loops=LOOPS_INFINITO):
        """Carrega e toca uma música de fundo configurada."""
        if nome not in self._trilhas:
            raise KeyError(f"Música '{nome}' não encontrada.")

        trilha = self._trilhas[nome]
        pygame.mixer.music.load(trilha["caminho"])
        pygame.mixer.music.set_volume(VOLUME_MUDO if self._mutado else trilha["volume"])
        pygame.mixer.music.play(loops)
        self._musica_atual = nome

    def tocar_efeito(self, nome, permitir_sobreposicao=False):
        """Toca um efeito sonoro configurado."""
        if nome not in self._efeitos:
            raise KeyError(f"Efeito '{nome}' não encontrado.")
        if self._mutado:
            return

        som = self._efeitos[nome]["som"]
        if permitir_sobreposicao or som.get_num_channels() == 0:
            som.play()

    def parar_musica(self):
        """Interrompe a reprodução da música de fundo atual."""
        pygame.mixer.music.stop()

    def pausar_musica(self):
        """Pausa a música de fundo atual."""
        pygame.mixer.music.pause()

    def retomar_musica(self):
        """Retoma a música de fundo pausada."""
        pygame.mixer.music.unpause()

    def definir_volume(self, nome, volume):
        """Ajusta o volume (0.0 a 1.0) de uma música ou efeito sonoro."""
        if nome in self._trilhas:
            self._trilhas[nome]["volume"] = volume
            if self._musica_atual == nome:
                pygame.mixer.music.set_volume(VOLUME_MUDO if self._mutado else volume)
            return
        if nome in self._efeitos:
            self._efeitos[nome]["volume"] = volume
            self._efeitos[nome]["som"].set_volume(VOLUME_MUDO if self._mutado else volume)
            return
        raise KeyError(f"Música ou efeito '{nome}' não encontrado.")

    def esta_mutado(self):
        """Retorna True se o áudio do jogo estiver mutado."""
        return self._mutado

    def _aplicar_volumes(self):
        if self._musica_atual in self._trilhas:
            volume_musica = VOLUME_MUDO if self._mutado else self._trilhas[self._musica_atual]["volume"]
            pygame.mixer.music.set_volume(volume_musica)

        for efeito in self._efeitos.values():
            efeito["som"].set_volume(VOLUME_MUDO if self._mutado else efeito["volume"])

    def mutar(self, ativo=True):
        """Ativa ou desativa o modo mudo para músicas e efeitos."""
        self._mutado = bool(ativo)
        self._aplicar_volumes()
        return self._mutado

    def alternar_mudo(self):
        """Alterna entre áudio ativo e mutado e retorna o novo estado."""
        return self.mutar(not self._mutado)
