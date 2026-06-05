"""Constantes de configuracao do jogo de sprites animados."""
import os

# --- Janela ---
LARGURA = 800
ALTURA = 480
FPS = 60
TITULO = "Jogo de Sprites Animados"

# --- Sprites do personagem ---
TAMANHO_FRAME = 64
ESCALA_PERSONAGEM = 1.5
QUADROS_PARADO = 2
QUADROS_ANDAR = 4
QUADROS_PULO = 1
QUADROS_QUEDA = 1
TOTAL_QUADROS = (QUADROS_PARADO + QUADROS_ANDAR + QUADROS_PULO
                 + QUADROS_QUEDA)
INICIO_X = 70
DURACAO_PARADO = 350  # ms por quadro
DURACAO_ANDAR = 110

# --- Moeda (coletavel animado) ---
TAMANHO_MOEDA = 30
QUADROS_MOEDA = 6
DURACAO_MOEDA = 90
PONTOS_POR_MOEDA = 10

# --- Inimigo ---
TAMANHO_INIMIGO = 44
QUADROS_INIMIGO = 2
DURACAO_INIMIGO = 260
VELOCIDADE_INIMIGO = 105.0
PONTOS_INIMIGO = 20

# --- Vidas e dano ---
VIDAS_INICIAIS = 2
DURACAO_INVULNERAVEL = 1.0  # segundos apos levar dano

# --- Cenario ---
CHAO_Y = 400
ALTURA_CHAO = ALTURA - CHAO_Y
VEL_NUVENS = 14.0     # rolagem automatica das nuvens (px/s)
FATOR_NUVENS = 0.10   # influencia do movimento do jogador no parallax

# --- Fases ---
# Cada fase define:
#   plataformas       (x, y_topo, largura, altura)
#   plataformas_moveis(x, y, largura, altura, eixo, alcance, velocidade)
#   moedas            (x_centro, y_centro)
#   inimigos          (x_min, x_max, y_da_superficie)
FASES = [
    {
        "plataformas": [(120, 330, 165, 22), (390, 300, 150, 22),
                        (600, 250, 150, 22)],
        "plataformas_moveis": [(310, 245, 110, 20, "h", 150, 78)],
        "moedas": [(160, 382), (720, 382), (175, 312), (245, 312),
                   (430, 282), (490, 282), (660, 232)],
        "inimigos": [(310, 560, CHAO_Y), (130, 275, 330)],
    },
    {
        "plataformas": [(80, 320, 150, 22), (300, 255, 150, 22),
                        (520, 315, 160, 22), (560, 210, 180, 22)],
        "plataformas_moveis": [(250, 228, 110, 20, "h", 200, 88)],
        "moedas": [(130, 382), (430, 382), (720, 382), (110, 302),
                   (170, 302), (360, 237), (585, 297), (640, 192)],
        "inimigos": [(250, 500, CHAO_Y), (300, 450, 255),
                     (530, 670, 315)],
    },
    {
        "plataformas": [(110, 335, 130, 20), (270, 270, 160, 20),
                        (480, 225, 140, 20), (630, 310, 150, 20)],
        "plataformas_moveis": [(290, 360, 120, 20, "h", 170, 98)],
        "moedas": [(170, 382), (560, 382), (730, 382), (155, 317),
                   (310, 252), (390, 252), (525, 207), (685, 292)],
        "inimigos": [(130, 420, CHAO_Y), (450, 720, CHAO_Y),
                     (285, 415, 270), (645, 765, 310)],
    },
]
TOTAL_FASES = len(FASES)

# --- Fisica (valores por segundo) ---
VELOCIDADE = 240.0
GRAVIDADE = 1400.0
FORCA_PULO = -560.0
VEL_MAX_QUEDA = 900.0

# --- Estados do jogo ---
ESTADO_MENU = "menu"
ESTADO_JOGANDO = "jogando"
ESTADO_FASE_CONCLUIDA = "fase_concluida"
ESTADO_VITORIA = "vitoria"
ESTADO_GAME_OVER = "game_over"
DURACAO_TRANSICAO = 1.8  # segundos da tela entre fases

# --- Cores ---
COR_CHAO = (94, 153, 84)
COR_CHAO_BORDA = (74, 123, 66)
COR_PLATAFORMA = (150, 110, 74)
COR_PLATAFORMA_TOPO = (110, 170, 92)
COR_PLATAFORMA_BORDA = (90, 64, 42)
COR_PAINEL = (20, 28, 44)
COR_DESTAQUE = (255, 205, 80)
COR_BRANCO = (245, 248, 252)
COR_INIMIGO = (168, 96, 200)
COR_INIMIGO_ESC = (118, 60, 150)
COR_VIDA = (224, 72, 96)
COR_GAME_OVER = (235, 96, 96)
COR_POEIRA = (224, 220, 205)

# --- Caminhos dos arquivos ---
PASTA_BASE = os.path.dirname(os.path.abspath(__file__))
PASTA_ASSETS = os.path.join(PASTA_BASE, "assets")
ARQ_SPRITESHEET = os.path.join(PASTA_ASSETS, "personagem.png")
ARQ_CEU = os.path.join(PASTA_ASSETS, "ceu.png")
ARQ_NUVENS = os.path.join(PASTA_ASSETS, "nuvens.png")
ARQ_MOEDA = os.path.join(PASTA_ASSETS, "moeda.png")
ARQ_INIMIGO = os.path.join(PASTA_ASSETS, "inimigo.png")
ARQ_SOM_PULO = os.path.join(PASTA_ASSETS, "som_pulo.wav")
ARQ_SOM_MOEDA = os.path.join(PASTA_ASSETS, "som_moeda.wav")
ARQ_SOM_DANO = os.path.join(PASTA_ASSETS, "som_dano.wav")
ARQ_SOM_PISAO = os.path.join(PASTA_ASSETS, "som_pisao.wav")
ARQ_FANFARRA = os.path.join(PASTA_ASSETS, "fanfarra.wav")
ARQ_MUSICA = os.path.join(PASTA_ASSETS, "musica.wav")
ARQ_RECORDE = os.path.join(PASTA_BASE, "recorde.json")
