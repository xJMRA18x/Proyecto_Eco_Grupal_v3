import pygame


NOMBRE = "La instalación abandonada"

ANCHO_MAPA = 2000
ALTO_MAPA = 1334


PAREDES = [
    # Bordes
    pygame.Rect(0, 0, 2000, 67),
    pygame.Rect(0, 67, 67, 1267),
    pygame.Rect(1933, 67, 67, 1267),
    pygame.Rect(0, 1267, 2000, 67),

    # Primer muro: se pasa por abajo
    pygame.Rect(
        400,
        67,
        67,
        933
    ),

    # Segundo muro: se pasa por arriba
    pygame.Rect(
        750,
        300,
        67,
        967
    ),

    # Tercer muro: se pasa por abajo
    pygame.Rect(
        1100,
        67,
        67,
        933
    ),

    # Cuarto muro: se pasa por arriba
    pygame.Rect(
        1450,
        300,
        67,
        967
    ),

    # Pequeños obstáculos
    pygame.Rect(180, 750, 130, 67),
    pygame.Rect(520, 500, 130, 67),
    pygame.Rect(870, 750, 130, 67),
    pygame.Rect(1220, 500, 130, 67),
    pygame.Rect(1600, 750, 130, 67),
]


SALIDA = pygame.Rect(
    1750,
    110,
    67,
    67
)


JUGADOR_INICIO = (
    120,
    1180
)


ENEMIGOS_INICIO = [
    (200, 700),
    (570, 1100),
    (900, 170),
    (1250, 1100),
    (1650, 170),
]


ORBES_LUZ = [
    (550, 1150),
    (900, 170),
    (1250, 1150),
    (1650, 170),
]


VELOCIDAD_ENEMIGOS = 1.9