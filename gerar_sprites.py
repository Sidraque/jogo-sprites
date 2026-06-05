"""Gera os assets graficos do jogo de forma procedural, usando apenas Pillow.
Nenhum arquivo de imagem externo e necessario.

Pode ser executado diretamente:  python3 gerar_sprites.py
"""
import os

from PIL import Image, ImageDraw

import config

# --- Paleta do robo ---
COR_CORPO = (96, 170, 205)
COR_CORPO_ESC = (54, 116, 156)
COR_CABECA = (124, 198, 228)
COR_VISOR = (244, 248, 252)
COR_PUPILA = (44, 58, 82)
COR_ANTENA = (255, 184, 74)
COR_MEMBRO = (88, 116, 146)
COR_MEMBRO_TRAS = (56, 78, 102)
COR_BORDA = (32, 44, 60)
COR_PE = (44, 58, 78)
COR_PE_TRAS = (30, 42, 58)

# --- Paleta da moeda ---
COR_MOEDA = (255, 206, 72)
COR_MOEDA_RIM = (206, 150, 42)
COR_MOEDA_CLARO = (255, 243, 200)

# --- Paleta do inimigo ---
COR_INIMIGO = (168, 96, 200)
COR_INIMIGO_ESC = (118, 60, 150)
COR_INIMIGO_CLARO = (205, 150, 230)

CENTRO_X = config.TAMANHO_FRAME // 2

# Parametros de cada quadro: (pe_frente, pe_tras, bob, braco, antena)
#   pe_*   = (dx, dy) deslocamento de cada pe
#   bob    = deslocamento vertical do corpo (positivo = para baixo)
#   braco  = deslocamento horizontal da mao
#   antena = deslocamento vertical da ponta da antena
QUADROS = [
    ((5, 0), (-5, 0), 0, 1, 0),      # parado 1
    ((5, 0), (-5, 0), 1, 0, -1),     # parado 2
    ((10, 0), (-10, 0), 0, -6, 0),   # andar 1
    ((4, -4), (-6, 0), -3, -2, 0),   # andar 2
    ((-10, 0), (10, 0), 0, 6, 0),    # andar 3
    ((-6, 0), (4, -4), -3, 2, 0),    # andar 4
    ((6, -9), (-6, -9), -3, -7, -2), # pulo (subindo)
    ((7, 2), (-7, 2), 2, 9, 1),      # queda (descendo)
]


def _membro(d, p1, p2, largura, cor):
    """Desenha um membro como linha colorida com contorno."""
    d.line([p1, p2], fill=COR_BORDA, width=largura + 2)
    d.line([p1, p2], fill=cor, width=largura)


def _desenhar_personagem(pe_frente, pe_tras, bob, braco, antena):
    """Desenha um quadro 64x64 do robo e devolve a imagem RGBA."""
    t = config.TAMANHO_FRAME
    img = Image.new("RGBA", (t, t), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    cx = CENTRO_X
    quadril_y = 45 + bob
    pe_base_y = 59

    # Perna de tras (desenhada primeiro, mais escura)
    pt = (cx + pe_tras[0], pe_base_y + pe_tras[1])
    _membro(d, (cx - 2, quadril_y), pt, 5, COR_MEMBRO_TRAS)
    d.ellipse([pt[0] - 5, pt[1] - 4, pt[0] + 6, pt[1] + 4],
              fill=COR_PE_TRAS, outline=COR_BORDA)

    # Corpo
    d.rounded_rectangle([cx - 9, 27 + bob, cx + 9, 46 + bob], radius=7,
                        fill=COR_CORPO, outline=COR_BORDA, width=2)
    d.rounded_rectangle([cx - 4, 33 + bob, cx + 5, 42 + bob], radius=2,
                        fill=COR_CORPO_ESC)
    d.ellipse([cx - 2, 35 + bob, cx + 2, 39 + bob], fill=COR_ANTENA)

    # Perna da frente
    pf = (cx + pe_frente[0], pe_base_y + pe_frente[1])
    _membro(d, (cx, quadril_y), pf, 5, COR_MEMBRO)
    d.ellipse([pf[0] - 6, pf[1] - 4, pf[0] + 5, pf[1] + 4],
              fill=COR_PE, outline=COR_BORDA)

    # Braco
    ombro = (cx + 5, 30 + bob)
    mao = (cx + 5 + braco, 40 + bob)
    _membro(d, ombro, mao, 4, COR_MEMBRO)
    d.ellipse([mao[0] - 4, mao[1] - 4, mao[0] + 4, mao[1] + 4],
              fill=COR_MEMBRO, outline=COR_BORDA)

    # Cabeca
    d.rounded_rectangle([cx - 11, 8 + bob, cx + 11, 27 + bob], radius=8,
                        fill=COR_CABECA, outline=COR_BORDA, width=2)

    # Antena
    topo = (cx, 8 + bob)
    ponta = (cx, 2 + bob + antena)
    d.line([topo, ponta], fill=COR_BORDA, width=3)
    d.ellipse([ponta[0] - 4, ponta[1] - 4, ponta[0] + 4, ponta[1] + 4],
              fill=COR_ANTENA, outline=COR_BORDA)

    # Visor / olho
    olho_cx = cx + 4
    olho_cy = 17 + bob
    d.ellipse([olho_cx - 5, olho_cy - 6, olho_cx + 5, olho_cy + 6],
              fill=COR_VISOR, outline=COR_BORDA, width=2)
    d.ellipse([olho_cx, olho_cy - 3, olho_cx + 4, olho_cy + 3],
              fill=COR_PUPILA)
    d.ellipse([olho_cx + 1, olho_cy - 2, olho_cx + 3, olho_cy],
              fill=COR_VISOR)

    return img


def gerar_spritesheet():
    t = config.TAMANHO_FRAME
    folha = Image.new("RGBA", (t * len(QUADROS), t), (0, 0, 0, 0))
    for i, params in enumerate(QUADROS):
        folha.paste(_desenhar_personagem(*params), (i * t, 0))
    folha.save(config.ARQ_SPRITESHEET)
    return config.ARQ_SPRITESHEET


def gerar_moeda():
    t = config.TAMANHO_MOEDA
    fatores = [1.0, 0.66, 0.22, 0.22, 0.66, 1.0]  # largura ao longo do giro
    folha = Image.new("RGBA", (t * len(fatores), t), (0, 0, 0, 0))
    cx = cy = t // 2
    semi_alt = (t - 6) // 2
    for i, fator in enumerate(fatores):
        quadro = Image.new("RGBA", (t, t), (0, 0, 0, 0))
        d = ImageDraw.Draw(quadro)
        semi_larg = max(2, round((t - 6) * fator / 2))
        d.ellipse([cx - semi_larg, cy - semi_alt, cx + semi_larg, cy + semi_alt],
                  fill=COR_MOEDA, outline=COR_MOEDA_RIM, width=2)
        if semi_larg >= 7:
            il, ia = semi_larg - 4, semi_alt - 4
            d.ellipse([cx - il, cy - ia, cx + il, cy + ia],
                      outline=COR_MOEDA_RIM, width=2)
            d.ellipse([cx - il + 1, cy - ia + 1, cx - il + 5, cy - ia + 6],
                      fill=COR_MOEDA_CLARO)
        folha.paste(quadro, (i * t, 0))
    folha.save(config.ARQ_MOEDA)
    return config.ARQ_MOEDA


def gerar_inimigo():
    t = config.TAMANHO_INIMIGO
    poses = [(1.0, 1.0), (1.16, 0.82)]  # (largura, altura) de cada quadro
    folha = Image.new("RGBA", (t * len(poses), t), (0, 0, 0, 0))
    cx = t // 2
    base_y = t - 3
    for i, (fator_larg, fator_alt) in enumerate(poses):
        quadro = Image.new("RGBA", (t, t), (0, 0, 0, 0))
        d = ImageDraw.Draw(quadro)
        semi_larg = round(16 * fator_larg)
        altura = round(30 * fator_alt)
        topo = base_y - altura

        d.ellipse([cx - semi_larg, topo, cx + semi_larg, base_y],
                  fill=COR_INIMIGO, outline=COR_INIMIGO_ESC, width=2)
        d.ellipse([cx - semi_larg + 4, topo + 3, cx - 2, topo + altura // 2],
                  fill=COR_INIMIGO_CLARO)

        olho_y = topo + round(altura * 0.55)
        for desloc in (-7, 7):
            ox = cx + desloc
            d.ellipse([ox - 5, olho_y - 6, ox + 5, olho_y + 6],
                      fill=(255, 255, 255), outline=COR_BORDA)
            d.ellipse([ox - 2, olho_y - 1, ox + 3, olho_y + 4],
                      fill=COR_BORDA)
        d.line([cx - 12, olho_y - 9, cx - 3, olho_y - 4],
               fill=COR_BORDA, width=3)
        d.line([cx + 12, olho_y - 9, cx + 3, olho_y - 4],
               fill=COR_BORDA, width=3)

        folha.paste(quadro, (i * t, 0))
    folha.save(config.ARQ_INIMIGO)
    return config.ARQ_INIMIGO


def _nuvem(d, x, y):
    branco = (250, 250, 252)
    for dx, dy, r in [(-26, 6, 18), (0, -4, 24), (26, 6, 18), (4, 10, 20)]:
        d.ellipse([x + dx - r, y + dy - r, x + dx + r, y + dy + r], fill=branco)


def gerar_ceu():
    """Desenha o fundo (ceu em gradiente, sol e colinas) e salva."""
    larg, alt = config.LARGURA, config.ALTURA
    img = Image.new("RGB", (larg, alt))
    d = ImageDraw.Draw(img)

    topo, base = (94, 165, 222), (198, 232, 244)
    for y in range(alt):
        prop = y / alt
        cor = tuple(int(topo[c] + (base[c] - topo[c]) * prop)
                    for c in range(3))
        d.line([(0, y), (larg, y)], fill=cor)

    sol_x, sol_y = 660, 90
    for raio, cor in [(70, (255, 240, 200)), (52, (255, 232, 170)),
                      (36, (255, 220, 120))]:
        d.ellipse([sol_x - raio, sol_y - raio, sol_x + raio, sol_y + raio],
                  fill=cor)

    d.ellipse([-120, 300, 320, 620], fill=(120, 178, 110))
    d.ellipse([260, 330, 720, 640], fill=(104, 162, 96))
    d.ellipse([560, 305, 980, 610], fill=(120, 178, 110))

    img.save(config.ARQ_CEU)
    return config.ARQ_CEU


def gerar_nuvens():
    """Desenha a camada de nuvens (transparente, rola em parallax) e salva."""
    img = Image.new("RGBA", (config.LARGURA, config.ALTURA), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for nx, ny in [(150, 95), (360, 60), (545, 130), (680, 80)]:
        _nuvem(d, nx, ny)
    img.save(config.ARQ_NUVENS)
    return config.ARQ_NUVENS


def gerar_todos_assets():
    os.makedirs(config.PASTA_ASSETS, exist_ok=True)
    return (gerar_spritesheet(), gerar_ceu(), gerar_nuvens(),
            gerar_moeda(), gerar_inimigo())


if __name__ == "__main__":
    for caminho in gerar_todos_assets():
        print(f"Imagem gerada: {caminho}")
