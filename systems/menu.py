import math

import pygame

from config.settings import (
    ANCHO,
    ALTO,
    NEGRO,
    BLANCO,
    GRIS_CLARO,
    AZUL_CLARO,
    VERDE,
    ROJO
)


# ==========================================================
# TEXTO CENTRADO
# ==========================================================

def texto_centrado(
    ventana,
    texto,
    fuente,
    color,
    y
):
    superficie = fuente.render(
        texto,
        True,
        color
    )

    rectangulo = superficie.get_rect(
        center=(ANCHO // 2, y)
    )

    ventana.blit(
        superficie,
        rectangulo
    )


# ==========================================================
# FONDO DEL MENÚ
# ==========================================================

def dibujar_fondo(
    ventana,
    fondo_menu,
    oscuridad=120
):
    if fondo_menu is not None:
        ventana.blit(
            fondo_menu,
            (0, 0)
        )
    else:
        ventana.fill(NEGRO)

    capa_oscura = pygame.Surface(
        (ANCHO, ALTO),
        pygame.SRCALPHA
    )

    capa_oscura.fill(
        (0, 0, 0, oscuridad)
    )

    ventana.blit(
        capa_oscura,
        (0, 0)
    )


# ==========================================================
# PARTÍCULAS ANIMADAS
# ==========================================================

def dibujar_particulas(ventana):
    """
    Dibuja partículas pequeñas que se mueven suavemente.
    No incluye círculos grandes tipo eco.
    """

    tiempo = pygame.time.get_ticks()

    for i in range(45):
        x = (
            i * 83
            + tiempo // 25
        ) % ANCHO

        y = (
            i * 47
            + int(
                math.sin(
                    tiempo / 600 + i
                ) * 20
            )
        ) % ALTO

        radio = 2 if i % 7 == 0 else 1

        pygame.draw.circle(
            ventana,
            (255, 255, 255),
            (x, y),
            radio
        )


# ==========================================================
# BOTÓN DEL MENÚ
# ==========================================================

def dibujar_boton(
    ventana,
    texto,
    rectangulo,
    seleccionado,
    fuente
):
    tiempo = pygame.time.get_ticks()

    superficie = pygame.Surface(
        (
            rectangulo.width,
            rectangulo.height
        ),
        pygame.SRCALPHA
    )

    if seleccionado:
        brillo = 170 + int(
            60 * math.sin(
                tiempo / 280
            )
        )

        color_fondo = (
            10,
            65,
            90,
            190
        )

        color_borde = (
            30,
            brillo,
            240,
            255
        )

        color_texto = VERDE

    else:
        color_fondo = (
            0,
            8,
            15,
            150
        )

        color_borde = (
            35,
            125,
            165,
            190
        )

        color_texto = GRIS_CLARO

    pygame.draw.rect(
        superficie,
        color_fondo,
        superficie.get_rect(),
        border_radius=12
    )

    pygame.draw.rect(
        superficie,
        color_borde,
        superficie.get_rect(),
        2,
        border_radius=12
    )

    texto_renderizado = fuente.render(
        texto,
        True,
        color_texto
    )

    superficie.blit(
        texto_renderizado,
        texto_renderizado.get_rect(
            center=(
                rectangulo.width // 2,
                rectangulo.height // 2
            )
        )
    )

    ventana.blit(
        superficie,
        rectangulo.topleft
    )


# ==========================================================
# MENÚ PRINCIPAL
# ==========================================================

def dibujar_menu_inicio(
    ventana,
    fondo_menu,
    opcion_menu,
    fuente_grande,
    fuente_mediana,
    fuente_pequena
):
    dibujar_fondo(
        ventana,
        fondo_menu,
        oscuridad=115
    )

    dibujar_particulas(ventana)

    # Título
    titulo = fuente_grande.render(
        "E C O",
        True,
        AZUL_CLARO
    )

    titulo_rect = titulo.get_rect(
        center=(
            ANCHO // 2,
            ALTO // 2 - 180
        )
    )

    ventana.blit(
        titulo,
        titulo_rect
    )

    texto_centrado(
        ventana,
        "ESCUCHA. REVELA. SOBREVIVE.",
        fuente_mediana,
        BLANCO,
        ALTO // 2 - 115
    )

    texto_centrado(
        ventana,
        "El sonido es tu única visión",
        fuente_pequena,
        GRIS_CLARO,
        ALTO // 2 - 78
    )

    opciones = [
        "JUGAR",
        "INSTRUCCIONES",
        "SALIR"
    ]

    ancho_boton = 350
    alto_boton = 62

    x_boton = (
        ANCHO // 2
        - ancho_boton // 2
    )

    y_inicial = ALTO // 2 - 20
    separacion = 82

    for indice, texto in enumerate(opciones):
        rectangulo = pygame.Rect(
            x_boton,
            y_inicial
            + indice * separacion,
            ancho_boton,
            alto_boton
        )

        dibujar_boton(
            ventana,
            texto,
            rectangulo,
            indice == opcion_menu,
            fuente_mediana
        )

    texto_centrado(
        ventana,
        "W/S o flechas: seleccionar",
        fuente_pequena,
        AZUL_CLARO,
        ALTO - 72
    )

    texto_centrado(
        ventana,
        "ENTER: confirmar",
        fuente_pequena,
        GRIS_CLARO,
        ALTO - 44
    )


# ==========================================================
# PANTALLA DE INSTRUCCIONES
# ==========================================================

def dibujar_instrucciones(
    ventana,
    fondo_menu,
    fuente_grande,
    fuente_mediana,
    fuente_pequena
):
    dibujar_fondo(
        ventana,
        fondo_menu,
        oscuridad=185
    )

    dibujar_particulas(ventana)

    panel_ancho = min(
        700,
        ANCHO - 80
    )

    panel_alto = min(
        520,
        ALTO - 80
    )

    panel_rect = pygame.Rect(
        ANCHO // 2
        - panel_ancho // 2,
        ALTO // 2
        - panel_alto // 2,
        panel_ancho,
        panel_alto
    )

    panel = pygame.Surface(
        (
            panel_ancho,
            panel_alto
        ),
        pygame.SRCALPHA
    )

    pygame.draw.rect(
        panel,
        (0, 7, 14, 220),
        panel.get_rect(),
        border_radius=18
    )

    pygame.draw.rect(
        panel,
        (40, 180, 230, 230),
        panel.get_rect(),
        2,
        border_radius=18
    )

    ventana.blit(
        panel,
        panel_rect
    )

    texto_centrado(
        ventana,
        "INSTRUCCIONES",
        fuente_grande,
        AZUL_CLARO,
        panel_rect.top + 65
    )

    instrucciones = [
        (
            "W A S D",
            "Mover al jugador por el laberinto."
        ),
        (
            "ESPACIO",
            "Emitir un pulso sonoro para revelar el entorno."
        ),
        (
            "ORBES",
            "Recogerlos para obtener luz temporal."
        ),
        (
            "ENEMIGOS",
            "Evita hacer ruido cuando estén cerca."
        ),
        (
            "P",
            "Pausar o continuar la partida."
        )
    ]

    y = panel_rect.top + 140

    for tecla, descripcion in instrucciones:
        tecla_render = fuente_mediana.render(
            tecla,
            True,
            VERDE
        )

        descripcion_render = fuente_pequena.render(
            descripcion,
            True,
            BLANCO
        )

        ventana.blit(
            tecla_render,
            tecla_render.get_rect(
                center=(
                    ANCHO // 2,
                    y
                )
            )
        )

        ventana.blit(
            descripcion_render,
            descripcion_render.get_rect(
                center=(
                    ANCHO // 2,
                    y + 29
                )
            )
        )

        y += 68

    texto_centrado(
        ventana,
        "ENTER, RETROCESO o ESC para volver",
        fuente_pequena,
        ROJO,
        panel_rect.bottom - 32
    )
