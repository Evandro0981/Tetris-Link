from os import path
import pygame

from config.configuracoes import (
    ALTURA_BOTAO_MENU,
    ALTURA_INPUT_IP,
    ALTURA_JANELA,
    ARQUIVO_FONTE_PADRAO,
    ARQUIVO_LOGO,
    DESLOCAMENTO_BOTAO_PRESSIONADO,
    EQUIPE_1,
    ESPESSURA_BORDA_BOTAO,
    INTERVALO_CURSOR_MS,
    LARGURA_BOTAO_MENU,
    LARGURA_JANELA,
    NOME_JOGO,
    NOMES_FUNCAO,
    PASTA_GRAFICOS,
    PASTA_IMG,
    PASTA_SRC,
    PROFUNDIDADE_BOTAO_3D,
    PROFUNDIDADE_CARD_TUTORIAL,
    PROFUNDIDADE_INPUT_3D,
    RAIO_BORDA_BOTAO,
    RAIO_BORDA_CARD_TUTORIAL,
    RAIO_BORDA_INPUT,
    TAMANHO_FONTE_BOTOES_FALLBACK,
    TAMANHO_FONTE_BOTOES_MENU,
    TAMANHO_FONTE_INPUT_MENU,
    TAMANHO_FONTE_ROTULO_FALLBACK,
    TAMANHO_FONTE_ROTULO_MENU,
    TAMANHO_FONTE_STATUS_MENU,
    TAMANHO_FONTE_SUBTITULO_FALLBACK,
    TAMANHO_FONTE_SUBTITULO_MENU,
    TAMANHO_FONTE_TITULO_FALLBACK,
    TAMANHO_FONTE_TITULO_MENU,
)
from config.cores import (
    AMARELO_VIVO,
    BRANCO,
    CIANO_NEON,
    CINZA_BOTAO,
    CINZA_BOTAO_DESABILITADO,
    CINZA_HOVER,
    CINZA_TEXTO_DESABILITADO,
    CINZA_TEXTO_INATIVO,
    COR_GRADE,
    COR_RELEVO,
    LINHA_COR,
)

TAMANHO_MAX_NOME = 20
LARGURA_CARD_NOMES = 840
ALTURA_CARD_NOMES = 500
LARGURA_INPUT_1V1 = 360
LARGURA_INPUT_2V2 = 420
LARGURA_LOGO_NOMES = 260


def _achar_arquivo(*partes):
    candidatos = [
        path.join(*partes),
        path.join(PASTA_SRC, *partes),
        path.join(path.dirname(__file__), *partes),
    ]
    return next((c for c in candidatos if path.exists(c)), None)


def _carregar_fonte(tamanho, fallback):
    caminho = _achar_arquivo(PASTA_GRAFICOS, ARQUIVO_FONTE_PADRAO)
    if caminho:
        try:
            return pygame.font.Font(caminho, tamanho)
        except Exception:
            pass
    return pygame.font.Font(None, fallback)


def limitar_nome(texto):
    """Garante que qualquer nome respeite o limite máximo de 20 caracteres."""
    return str(texto)[:TAMANHO_MAX_NOME]


class TelaNomes:
    """Tela intermediária para inserção de nomes (1vs1) e nome da equipe (2vs2)."""

    def __init__(
        self,
        superficie,
        ao_confirmar_1v1,
        ao_confirmar_2v2,
        ao_voltar=None,
        obter_pos_mouse=pygame.mouse.get_pos,
    ):
        self._superficie = superficie
        self._ao_confirmar_1v1 = ao_confirmar_1v1
        self._ao_confirmar_2v2 = ao_confirmar_2v2
        self._ao_voltar = ao_voltar
        self._obter_pos_mouse = obter_pos_mouse

        self._fonte_titulo = _carregar_fonte(TAMANHO_FONTE_TITULO_MENU - 8, TAMANHO_FONTE_TITULO_FALLBACK)
        self._fonte_rotulo = _carregar_fonte(TAMANHO_FONTE_ROTULO_MENU + 2, TAMANHO_FONTE_ROTULO_FALLBACK)
        self._fonte_sub = _carregar_fonte(TAMANHO_FONTE_SUBTITULO_MENU + 2, TAMANHO_FONTE_SUBTITULO_FALLBACK)
        self._fonte_input = _carregar_fonte(TAMANHO_FONTE_INPUT_MENU, TAMANHO_FONTE_BOTOES_FALLBACK)
        self._fonte_input_compacta = _carregar_fonte(15, 20)
        self._fonte_botao = _carregar_fonte(TAMANHO_FONTE_BOTOES_MENU, TAMANHO_FONTE_BOTOES_FALLBACK)
        self._fonte_status = _carregar_fonte(TAMANHO_FONTE_STATUS_MENU, TAMANHO_FONTE_ROTULO_FALLBACK)

        self._logo = None
        caminho_logo = _achar_arquivo(PASTA_IMG, ARQUIVO_LOGO)
        if caminho_logo:
            try:
                img = pygame.image.load(caminho_logo)
                altura_logo = int(LARGURA_LOGO_NOMES * img.get_height() / img.get_width())
                self._logo = pygame.transform.smoothscale(img, (LARGURA_LOGO_NOMES, altura_logo))
            except Exception:
                self._logo = None

        self._rect_card = pygame.Rect(
            (LARGURA_JANELA - LARGURA_CARD_NOMES) // 2,
            (ALTURA_JANELA - ALTURA_CARD_NOMES) // 2,
            LARGURA_CARD_NOMES,
            ALTURA_CARD_NOMES,
        )

        centro_x = self._rect_card.centerx
        y_inputs_1v1 = self._rect_card.y + 230
        self._rects_inputs_1v1 = [
            pygame.Rect(self._rect_card.x + 40, y_inputs_1v1, LARGURA_INPUT_1V1, ALTURA_INPUT_IP),
            pygame.Rect(self._rect_card.right - 40 - LARGURA_INPUT_1V1, y_inputs_1v1, LARGURA_INPUT_1V1, ALTURA_INPUT_IP),
        ]
        self._rect_input_2v2 = pygame.Rect(
            centro_x - (LARGURA_INPUT_2V2 // 2),
            self._rect_card.y + 240,
            LARGURA_INPUT_2V2,
            ALTURA_INPUT_IP,
        )
        self._rect_botao = pygame.Rect(
            centro_x - (LARGURA_BOTAO_MENU // 2),
            self._rect_card.y + 345,
            LARGURA_BOTAO_MENU,
            ALTURA_BOTAO_MENU,
        )

        self._modo = "1v1"
        self._valores = ["Jogador 1", "Jogador 2"]
        self._campo_ativo = 0
        self._confirmado = False
        self._escolhe_nome_equipe = True
        self._texto_espera = ""
        self._info_2v2 = ""
        self._total_equipes = 2

    def configurar_1v1(self):
        self._modo = "1v1"
        self._valores = ["Jogador 1", "Jogador 2"]
        self._campo_ativo = 0
        self._confirmado = False
        self._escolhe_nome_equipe = True
        self._texto_espera = ""
        self._info_2v2 = ""

    def configurar_2v2(self, papel, escolhe_nome_equipe=True, total_equipes=2):
        self._modo = "2v2"
        numero_equipe = "1" if (papel or "").startswith(EQUIPE_1) else "2"
        chave_funcao = (papel or "").split("_")[-1]
        nome_funcao = NOMES_FUNCAO.get(chave_funcao, "")

        self._valores = [f"Equipe {numero_equipe}"]
        self._escolhe_nome_equipe = bool(escolhe_nome_equipe)
        self._campo_ativo = 0 if self._escolhe_nome_equipe else None
        self._confirmado = False
        self._texto_espera = ""
        self._info_2v2 = f"Equipe {numero_equipe} ({nome_funcao})"
        self._total_equipes = total_equipes

    def definir_espera_inicio(self, confirmados, total):
        self._texto_espera = f"Aguardando escolha de nome... ({confirmados}/{total})"

    def _rects_ativos(self):
        if self._modo == "1v1":
            return self._rects_inputs_1v1
        if self._escolhe_nome_equipe:
            return [self._rect_input_2v2]
        return []

    def _confirmar(self):
        if self._confirmado:
            return
        if self._modo == "2v2" and not self._escolhe_nome_equipe:
            return
        self._restaurar_cursor()
        if self._modo == "1v1":
            nome_1 = limitar_nome(self._valores[0]).strip() or "Player 1"
            nome_2 = limitar_nome(self._valores[1]).strip() or "Player 2"
            self._ao_confirmar_1v1([nome_1, nome_2])
        else:
            self._confirmado = True
            self._campo_ativo = None
            nome_equipe = limitar_nome(self._valores[0]).strip() or self._valores[0]
            if not self._texto_espera:
                self._texto_espera = f"Aguardando escolha de nome... (1/{self._total_equipes})"
            self._ao_confirmar_2v2(nome_equipe)

    def _restaurar_cursor(self):
        try:
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
        except Exception:
            pass

    def tratar_evento(self, evento):
        rects = self._rects_ativos()

        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            if not self._confirmado and rects:
                clicou_input = False
                for idx, rect in enumerate(rects):
                    if rect.collidepoint(evento.pos):
                        self._campo_ativo = idx
                        clicou_input = True
                        break
                if not clicou_input:
                    self._campo_ativo = None

                if self._rect_botao.collidepoint(evento.pos):
                    self._confirmar()
            return

        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_ESCAPE and self._ao_voltar:
                self._restaurar_cursor()
                self._ao_voltar()
                return

            if self._confirmado or not rects:
                return

            if evento.key == pygame.K_TAB:
                if self._campo_ativo is None:
                    self._campo_ativo = 0
                else:
                    self._campo_ativo = (self._campo_ativo + 1) % len(rects)
            elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self._confirmar()
            elif self._campo_ativo is not None:
                if evento.key == pygame.K_BACKSPACE:
                    self._valores[self._campo_ativo] = self._valores[self._campo_ativo][:-1]
                elif evento.unicode and evento.unicode.isprintable() and len(self._valores[self._campo_ativo]) < TAMANHO_MAX_NOME:
                    self._valores[self._campo_ativo] += evento.unicode

    def _desenhar_input(self, rect, texto, ativo, travado):
        pos_mouse = self._obter_pos_mouse()
        hover = rect.collidepoint(pos_mouse) and not travado

        relevo = rect.move(0, PROFUNDIDADE_INPUT_3D)
        pygame.draw.rect(self._superficie, COR_RELEVO, relevo, border_radius=RAIO_BORDA_INPUT)

        cor_fundo = CINZA_BOTAO_DESABILITADO if travado else CINZA_BOTAO
        cor_borda = CIANO_NEON if ativo and not travado else (CINZA_TEXTO_DESABILITADO if travado else BRANCO)
        cor_texto = CINZA_TEXTO_INATIVO if travado else BRANCO

        pygame.draw.rect(self._superficie, cor_fundo, rect, border_radius=RAIO_BORDA_INPUT)
        pygame.draw.rect(self._superficie, cor_borda, rect, width=ESPESSURA_BORDA_BOTAO, border_radius=RAIO_BORDA_INPUT)

        fonte = self._fonte_input
        if fonte.size(texto)[0] > rect.width - 24:
            fonte = self._fonte_input_compacta

        surf_texto = fonte.render(texto, True, cor_texto)
        rect_texto = surf_texto.get_rect(center=rect.center)
        self._superficie.blit(surf_texto, rect_texto)

        if ativo and not travado and (pygame.time.get_ticks() // INTERVALO_CURSOR_MS) % 2 == 0:
            surf_cursor = fonte.render("|", True, CIANO_NEON)
            self._superficie.blit(surf_cursor, (rect_texto.right + 2, rect_texto.y))

        return hover

    def _desenhar_botao(self, rect, texto, ativo):
        pos_mouse = self._obter_pos_mouse()
        hover = rect.collidepoint(pos_mouse) and ativo
        pressionado = hover and pygame.mouse.get_pressed()[0]

        deslocamento = DESLOCAMENTO_BOTAO_PRESSIONADO if pressionado else 0
        cor_fundo = CINZA_BOTAO_DESABILITADO if not ativo else (CINZA_HOVER if hover else CINZA_BOTAO)
        cor_texto = BRANCO if ativo else CINZA_TEXTO_DESABILITADO

        relevo = rect.move(0, PROFUNDIDADE_BOTAO_3D)
        pygame.draw.rect(self._superficie, COR_RELEVO, relevo, border_radius=RAIO_BORDA_BOTAO)

        face = rect.move(0, deslocamento)
        pygame.draw.rect(self._superficie, cor_fundo, face, border_radius=RAIO_BORDA_BOTAO)
        pygame.draw.rect(self._superficie, BRANCO if ativo else CINZA_TEXTO_DESABILITADO, face, width=ESPESSURA_BORDA_BOTAO, border_radius=RAIO_BORDA_BOTAO)

        surf_texto = self._fonte_botao.render(texto, True, cor_texto)
        self._superficie.blit(surf_texto, surf_texto.get_rect(center=face.center))
        return hover

    def desenhar(self):
        card = self._rect_card
        centro_x = card.centerx

        # Card principal com relevo 3D no estilo do projeto
        relevo = card.move(0, PROFUNDIDADE_CARD_TUTORIAL)
        pygame.draw.rect(self._superficie, COR_RELEVO, relevo, border_radius=RAIO_BORDA_CARD_TUTORIAL)
        pygame.draw.rect(self._superficie, CINZA_BOTAO, card, border_radius=RAIO_BORDA_CARD_TUTORIAL)
        pygame.draw.rect(self._superficie, BRANCO, card, width=ESPESSURA_BORDA_BOTAO, border_radius=RAIO_BORDA_CARD_TUTORIAL)

        # Logo no topo do card
        y_logo = card.y + 22
        if self._logo:
            self._superficie.blit(self._logo, self._logo.get_rect(midtop=(centro_x, y_logo)))
            y_separador = y_logo + self._logo.get_height() + 14
        else:
            surf_nome = self._fonte_titulo.render(NOME_JOGO, True, BRANCO)
            self._superficie.blit(surf_nome, surf_nome.get_rect(midtop=(centro_x, y_logo)))
            y_separador = y_logo + 48

        pygame.draw.line(
            self._superficie,
            COR_GRADE,
            (card.x + 40, y_separador),
            (card.right - 40, y_separador),
            2,
        )

        hover_input = False
        hover_botao = False

        if self._modo == "1v1":
            surf_titulo = self._fonte_titulo.render("Insira seus nomes", True, BRANCO)
            self._superficie.blit(surf_titulo, surf_titulo.get_rect(center=(centro_x, card.y + 142)))

            sub_esq = self._fonte_sub.render("Jogador 1 (WASD) - Esquerda", True, CIANO_NEON)
            self._superficie.blit(sub_esq, sub_esq.get_rect(center=(self._rects_inputs_1v1[0].centerx, self._rects_inputs_1v1[0].y - 20)))

            sub_dir = self._fonte_sub.render("Jogador 2 (Setas) - Direita", True, AMARELO_VIVO)
            self._superficie.blit(sub_dir, sub_dir.get_rect(center=(self._rects_inputs_1v1[1].centerx, self._rects_inputs_1v1[1].y - 20)))

            for idx, rect in enumerate(self._rects_inputs_1v1):
                if self._desenhar_input(rect, self._valores[idx], self._campo_ativo == idx, False):
                    hover_input = True

            hover_botao = self._desenhar_botao(self._rect_botao, "COMEÇAR", True)
            surf_dica = self._fonte_sub.render(f"Máximo de {TAMANHO_MAX_NOME} caracteres", True, LINHA_COR)
            self._superficie.blit(surf_dica, surf_dica.get_rect(center=(centro_x, card.y + 440)))
        else:
            if self._info_2v2:
                surf_info = self._fonte_sub.render(self._info_2v2, True, CIANO_NEON)
                self._superficie.blit(surf_info, surf_info.get_rect(center=(centro_x, card.y + 142)))

            if self._escolhe_nome_equipe:
                lbl_equipe = self._fonte_rotulo.render("Insira o nome da sua equipe", True, BRANCO)
                self._superficie.blit(lbl_equipe, lbl_equipe.get_rect(center=(centro_x, self._rect_input_2v2.y - 26)))

                hover_input = self._desenhar_input(
                    self._rect_input_2v2,
                    self._valores[0],
                    self._campo_ativo == 0,
                    self._confirmado,
                )
                hover_botao = self._desenhar_botao(self._rect_botao, "INICIAR", not self._confirmado)

                if self._texto_espera:
                    surf_espera = self._fonte_status.render(self._texto_espera, True, AMARELO_VIVO)
                    self._superficie.blit(surf_espera, surf_espera.get_rect(center=(centro_x, card.y + 440)))
                else:
                    surf_dica = self._fonte_sub.render(f"Máximo de {TAMANHO_MAX_NOME} caracteres", True, LINHA_COR)
                    self._superficie.blit(surf_dica, surf_dica.get_rect(center=(centro_x, card.y + 440)))
            else:
                surf_aguardando = self._fonte_titulo.render("Aguardando escolha de nome...", True, AMARELO_VIVO)
                self._superficie.blit(surf_aguardando, surf_aguardando.get_rect(center=(centro_x, card.y + 275)))
                if self._texto_espera:
                    surf_prog = self._fonte_status.render(self._texto_espera, True, LINHA_COR)
                    self._superficie.blit(surf_prog, surf_prog.get_rect(center=(centro_x, card.y + 335)))

        try:
            if hover_botao:
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
            elif hover_input:
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_IBEAM)
            else:
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
        except Exception:
            pass
