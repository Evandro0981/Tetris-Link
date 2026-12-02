# Pasta onde as músicas estarão armazenadas.
PATH_MUSICAS = "audio"

# Configurações padrão de reprodução
TIPO_MUSICA = "musica"
TIPO_EFEITO = "efeito"
VOLUME_PADRAO = 0.3
VOLUME_EFEITO_PADRAO = 0.5
VOLUME_MUDO = 0
LOOPS_INFINITO = -1

# Nomes das trilhas e efeitos
MUSICA_TEMA = "tema"
EFEITO_LINHA_COMPLETADA = "linha_completada"

# Dicionário de músicas e efeitos sonoros do jogo.
MUSICAS = {
    MUSICA_TEMA: {
        "arquivo": "Tetris_theme.mp3",
        "volume": VOLUME_PADRAO,
        "tipo": TIPO_MUSICA,
    },
    EFEITO_LINHA_COMPLETADA: {
        "arquivo": "Tetris_clear_line.mp3",
        "volume": VOLUME_EFEITO_PADRAO,
        "tipo": TIPO_EFEITO,
    },
}
