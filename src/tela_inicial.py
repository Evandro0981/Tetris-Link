from tela_como_jogar import TelaComoJogar
from config.configuracoes import *
from os import path
import pygame
import math
from easter_egg import DetectorKonami, arco_iris

class TelaInicial:
    def __init__(self, superficie, ao_iniciar, rede, obter_pos_mouse=pygame.mouse.get_pos, ao_konami=None):
        self.superficie = superficie
        self.ao_iniciar = ao_iniciar
        self.rede = rede
        self.obter_pos_mouse = obter_pos_mouse
        self.ao_konami = ao_konami
        self.detector_konami = DetectorKonami()
        self.inicio_mensagem_easter_egg = None
        self.status_conexao = ""

        # Fontes do jogo
        caminhos_fonte = [
            path.join(PASTA_GRAFICOS, ARQUIVO_FONTE_PADRAO),
            path.join(PASTA_SRC, PASTA_GRAFICOS, ARQUIVO_FONTE_PADRAO),
            path.join(path.dirname(__file__), PASTA_GRAFICOS, ARQUIVO_FONTE_PADRAO),
            path.join(path.dirname(__file__), '..', PASTA_GRAFICOS, ARQUIVO_FONTE_PADRAO),
        ]
        caminho_fonte = next((p for p in caminhos_fonte if path.exists(p)), None)

        if caminho_fonte:
            self.fonte_botoes = pygame.font.Font(caminho_fonte, TAMANHO_FONTE_BOTOES_MENU)
            self.fonte_rotulo = pygame.font.Font(caminho_fonte, TAMANHO_FONTE_ROTULO_MENU)
            self.fonte_input = pygame.font.Font(caminho_fonte, TAMANHO_FONTE_INPUT_MENU)
            self.fonte_titulo = pygame.font.Font(caminho_fonte, TAMANHO_FONTE_TITULO_MENU)
            self.fonte_status = pygame.font.Font(caminho_fonte, TAMANHO_FONTE_STATUS_MENU)
            self.fonte_subtitulo = pygame.font.Font(caminho_fonte, TAMANHO_FONTE_SUBTITULO_MENU)
        else:
            self.fonte_botoes = pygame.font.Font(None, TAMANHO_FONTE_BOTOES_FALLBACK)
            self.fonte_rotulo = pygame.font.Font(None, TAMANHO_FONTE_ROTULO_FALLBACK)
            self.fonte_input = pygame.font.Font(None, TAMANHO_FONTE_BOTOES_FALLBACK)
            self.fonte_titulo = pygame.font.Font(None, TAMANHO_FONTE_TITULO_FALLBACK)
            self.fonte_status = pygame.font.Font(None, TAMANHO_FONTE_ROTULO_FALLBACK)
            self.fonte_subtitulo = pygame.font.Font(None, TAMANHO_FONTE_SUBTITULO_FALLBACK)

        self.fonte = self.fonte_botoes
        self.fonte_instrucoes = pygame.font.Font(None, TAMANHO_FONTE_INSTRUCOES)

        # Carregar Logo
        caminhos_logo = [
            path.join(PASTA_IMG, ARQUIVO_LOGO),
            path.join(PASTA_SRC, PASTA_IMG, ARQUIVO_LOGO),
            path.join(path.dirname(__file__), PASTA_IMG, ARQUIVO_LOGO),
            path.join(path.dirname(__file__), '..', PASTA_IMG, ARQUIVO_LOGO),
        ]
        caminho_logo = next((p for p in caminhos_logo if path.exists(p)), None)
        self.logo = None
        img_logo = None
        if caminho_logo:
            try:
                img_logo = pygame.image.load(caminho_logo)
                largura_logo = LARGURA_LOGO_INICIAL
                altura_logo = int(largura_logo * img_logo.get_height() / img_logo.get_width())
                self.logo = pygame.transform.smoothscale(img_logo, (largura_logo, altura_logo))
            except Exception as e:
                print(f"Erro ao carregar imagem da logo: {e}")

        self.mostrar_como_jogar = False

        largura_tela = self.superficie.get_width()
        altura_tela = self.superficie.get_height()
        centro_x = largura_tela // 2

        # Dimensões e posicionamento dos botões (1 VERSUS 1, 2 VERSUS 2, COMO JOGAR)
        largura_botao = LARGURA_BOTAO_MENU
        altura_botao = ALTURA_BOTAO_MENU
        espaco_botoes = ESPACO_BOTOES_MENU
        total_largura_botoes = (largura_botao * 3) + (espaco_botoes * 2)
        x_inicial = (largura_tela - total_largura_botoes) // 2
        y_botoes = Y_BOTOES_MENU

        self.rect_botao_1v1 = pygame.Rect(x_inicial, y_botoes, largura_botao, altura_botao)
        self.rect_botao_2v2 = pygame.Rect(x_inicial + largura_botao + espaco_botoes, y_botoes, largura_botao, altura_botao)
        self.rect_botao_como_jogar = pygame.Rect(x_inicial + 2 * (largura_botao + espaco_botoes), y_botoes, largura_botao, altura_botao)

        # Aliases para manter compatibilidade total
        self.rect_botao_iniciar = self.rect_botao_1v1
        self.rect_botao_conectar = self.rect_botao_2v2

        # Subtítulos dos botões
        self.subtitulos = SUBTITULOS_MENU

        # Campo de IP do Servidor (abaixo do botão 2 VERSUS 2 e seu subtítulo)
        largura_input = LARGURA_INPUT_IP
        altura_input = ALTURA_INPUT_IP
        self.ip_servidor = IP_SERVIDOR_PADRAO
        self.input_ativo = False
        self.y_label_ip = y_botoes + altura_botao + OFFSET_Y_LABEL_IP
        self.rect_input = pygame.Rect(centro_x - (largura_input // 2), self.y_label_ip + OFFSET_Y_INPUT_IP, largura_input, altura_input)

        # Tela COMO JOGAR (tutorial em páginas, com a logo no topo)
        self.tela_como_jogar = TelaComoJogar(self.superficie, self.desenhar_botao_3d, img_logo)

    def conectar(self):
        sucesso = self.rede.conectar(self.ip_servidor)
        if sucesso:
            self.status_conexao = "Conectado! Aguardando jogadores..."
            if arco_iris.ativo:
                self.rede.enviar({"tipo": "EASTER_EGG"})
        else:
            self.status_conexao = "Erro ao conectar. Verifique o IP."

    def tratar_evento(self, evento):
        if self.mostrar_como_jogar:
            if self.tela_como_jogar.tratar_evento(evento):
                self.mostrar_como_jogar = False
            return

        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            if self.rect_input.collidepoint(evento.pos):
                self.input_ativo = True
            else:
                self.input_ativo = False

            if self.rect_botao_2v2.collidepoint(evento.pos):
                self.conectar()
            elif self.rect_botao_1v1.collidepoint(evento.pos):
                if self.rede.conectado:
                    # Conectado: quem inicia a partida é o servidor, quando houver 4 jogadores
                    self.status_conexao = "Aguardando os 4 jogadores..."
                else:
                    try:
                        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
                    except Exception:
                        pass
                    self.ao_iniciar()
            elif self.rect_botao_como_jogar.collidepoint(evento.pos):
                self.tela_como_jogar.abrir()
                self.mostrar_como_jogar = True

        elif evento.type == pygame.KEYDOWN and self.input_ativo:
            if evento.key == pygame.K_BACKSPACE:
                self.ip_servidor = self.ip_servidor[:-1]
            elif evento.key == pygame.K_RETURN:
                self.conectar()
            else:
                if len(self.ip_servidor) < TAMANHO_MAX_IP and evento.unicode.isprintable():
                    self.ip_servidor += evento.unicode
        elif evento.type == pygame.KEYDOWN and not self.input_ativo:
            if self.detector_konami.registrar_tecla(evento.key) and self.ao_konami:
                self.ao_konami()
        
    def desenhar_botao_3d(self, rect, texto, ativo=True):
        pos_mouse = self.obter_pos_mouse()
        hover = rect.collidepoint(pos_mouse) and ativo
        pressionado = hover and pygame.mouse.get_pressed()[0]

        deslocamento = DESLOCAMENTO_BOTAO_PRESSIONADO if pressionado else 0
        profundidade = PROFUNDIDADE_BOTAO_3D

        cor_fundo = CINZA_HOVER if hover else CINZA_BOTAO
        cor_texto = BRANCO if ativo else CINZA_TEXTO_INATIVO

        # 1. Relevo 3D na parte de baixo (#c2bfff)
        rect_relevo = pygame.Rect(rect.x, rect.y + profundidade, rect.width, rect.height)
        pygame.draw.rect(self.superficie, COR_RELEVO, rect_relevo, border_radius=RAIO_BORDA_BOTAO)

        # 2. Face do botão com borda branca
        rect_face = pygame.Rect(rect.x, rect.y + deslocamento, rect.width, rect.height)
        pygame.draw.rect(self.superficie, cor_fundo, rect_face, border_radius=RAIO_BORDA_BOTAO)
        pygame.draw.rect(self.superficie, BRANCO, rect_face, width=ESPESSURA_BORDA_BOTAO, border_radius=RAIO_BORDA_BOTAO)

        # 3. Texto centralizado
        texto_surf = self.fonte_botoes.render(texto, True, cor_texto)
        self.superficie.blit(texto_surf, texto_surf.get_rect(center=rect_face.center))

        return hover

    def desenhar_input_3d(self):
        pos_mouse = self.obter_pos_mouse()
        hover = self.rect_input.collidepoint(pos_mouse)

        profundidade = PROFUNDIDADE_INPUT_3D

        # 1. Relevo 3D debaixo da borda branca (#c2bfff)
        rect_relevo = pygame.Rect(self.rect_input.x, self.rect_input.y + profundidade, self.rect_input.width, self.rect_input.height)
        pygame.draw.rect(self.superficie, COR_RELEVO, rect_relevo, border_radius=RAIO_BORDA_INPUT)

        # 2. Face do campo de input com borda branca
        pygame.draw.rect(self.superficie, CINZA_BOTAO, self.rect_input, border_radius=RAIO_BORDA_INPUT)
        pygame.draw.rect(self.superficie, BRANCO, self.rect_input, width=ESPESSURA_BORDA_BOTAO, border_radius=RAIO_BORDA_INPUT)

        # 3. Texto do IP centralizado
        surf_ip = self.fonte_input.render(self.ip_servidor, True, BRANCO)
        rect_ip = surf_ip.get_rect(center=self.rect_input.center)
        self.superficie.blit(surf_ip, rect_ip)

        # Cursor piscando sem deslocar o texto
        if self.input_ativo and (pygame.time.get_ticks() // INTERVALO_CURSOR_MS) % 2 == 0:
            surf_cursor = self.fonte_input.render("|", True, BRANCO)
            self.superficie.blit(surf_cursor, (rect_ip.right + 2, rect_ip.y))

        return hover

    def mostrar_mensagem_easter_egg(self):
        self.inicio_mensagem_easter_egg = pygame.time.get_ticks()
    
    def desenhar(self):
        largura_tela = self.superficie.get_width()
        altura_tela = self.superficie.get_height()
        centro_x = largura_tela // 2

        if self.mostrar_como_jogar:
            self.tela_como_jogar.desenhar()
            return

        # --- Tela Inicial Padrão ---
        # 1. Logo no meio da tela com leve flutuação suave
        if self.logo:
            tempo = pygame.time.get_ticks() / MS_POR_SEGUNDO
            flutuacao = math.sin(tempo * VELOCIDADE_FLUTUACAO_LOGO) * AMPLITUDE_FLUTUACAO_LOGO
            rect_logo = self.logo.get_rect(center=(centro_x, int(Y_BASE_LOGO + flutuacao)))
            self.superficie.blit(self.logo, rect_logo)
        else:
            titulo = self.fonte_titulo.render(NOME_JOGO, True, BRANCO)
            self.superficie.blit(titulo, titulo.get_rect(center=(centro_x, Y_BASE_LOGO)))

        # 2. Botões horizontais: 1 VERSUS 1 | 2 VERSUS 2 | COMO JOGAR
        hover_1v1 = self.desenhar_botao_3d(self.rect_botao_1v1, TEXTO_BOTAO_1V1)
        hover_2v2 = self.desenhar_botao_3d(self.rect_botao_2v2, TEXTO_BOTAO_2V2)
        hover_como_jogar = self.desenhar_botao_3d(self.rect_botao_como_jogar, TEXTO_BOTAO_COMO_JOGAR)

        # Subtítulos dos botões com a fonte Russo_One
        sub_1v1 = self.fonte_subtitulo.render(self.subtitulos['1v1'], True, LINHA_COR)
        self.superficie.blit(sub_1v1, sub_1v1.get_rect(center=(self.rect_botao_1v1.centerx, self.rect_botao_1v1.bottom + OFFSET_Y_SUBTITULO_BOTAO)))

        sub_2v2 = self.fonte_subtitulo.render(self.subtitulos['2v2'], True, LINHA_COR)
        self.superficie.blit(sub_2v2, sub_2v2.get_rect(center=(self.rect_botao_2v2.centerx, self.rect_botao_2v2.bottom + OFFSET_Y_SUBTITULO_BOTAO)))

        sub_como = self.fonte_subtitulo.render(self.subtitulos['como_jogar'], True, LINHA_COR)
        self.superficie.blit(sub_como, sub_como.get_rect(center=(self.rect_botao_como_jogar.centerx, self.rect_botao_como_jogar.bottom + OFFSET_Y_SUBTITULO_BOTAO)))

        # 3. Rótulo "IP DO SERVIDOR:"
        texto_label = self.fonte_rotulo.render(TEXTO_LABEL_IP, True, BRANCO)
        rect_label = texto_label.get_rect(center=(self.rect_input.centerx, self.y_label_ip))
        self.superficie.blit(texto_label, rect_label)

        # 4. Campo de Input 3D
        hover_input = self.desenhar_input_3d()

        # 5. Status da Conexão
        if self.status_conexao:
            if "Erro" in self.status_conexao:
                cor_status = VERMELHO
            elif "Conectado" in self.status_conexao:
                cor_status = VERDE
            else:
                cor_status = AMARELO
            texto_status = self.fonte_status.render(self.status_conexao, True, cor_status)
            rect_status = texto_status.get_rect(center=(self.rect_input.centerx, self.rect_input.bottom + OFFSET_Y_STATUS_CONEXAO))
            self.superficie.blit(texto_status, rect_status)

        # Aviso do easter egg (some sozinho depois de alguns segundos)
        if self.inicio_mensagem_easter_egg is not None:
            decorrido = pygame.time.get_ticks() - self.inicio_mensagem_easter_egg
            if decorrido < DURACAO_MENSAGEM_EASTER_EGG_MS:
                texto_egg = self.fonte_rotulo.render(TEXTO_EASTER_EGG_ATIVADO, True, arco_iris.cor_do_tempo())
                self.superficie.blit(texto_egg, texto_egg.get_rect(center=(self.rect_input.centerx, self.rect_input.bottom + OFFSET_Y_MENSAGEM_EASTER_EGG)))
            else:
                self.inicio_mensagem_easter_egg = None
        
        # 6. Atualização do cursor do mouse
        try:
            if hover_1v1 or hover_2v2 or hover_como_jogar:
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
            elif hover_input:
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_IBEAM)
            else:
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
        except Exception:
            pass
