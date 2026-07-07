import pygame


NOMBRE = "El laberinto"

ANCHO_MAPA = 2000
ALTO_MAPA = 1334


PAREDES = [
    pygame.Rect(0, 0, 2000, 67),
    pygame.Rect(0, 67, 67, 1267),
    pygame.Rect(867, 67, 67, 400),
    pygame.Rect(1400, 67, 67, 400),
    pygame.Rect(1933, 67, 67, 1267),
    pygame.Rect(200, 200, 467, 67),
    pygame.Rect(1067, 200, 200, 67),
    pygame.Rect(1600, 200, 200, 67),
    pygame.Rect(67, 400, 467, 67),
    pygame.Rect(733, 400, 133, 67),
    pygame.Rect(1067, 400, 333, 67),
    pygame.Rect(1467, 400, 133, 67),
    pygame.Rect(1800, 400, 133, 67),
    pygame.Rect(1467, 467, 67, 333),
    pygame.Rect(200, 600, 133, 133),
    pygame.Rect(533, 600, 333, 67),
    pygame.Rect(1067, 600, 267, 67),
    pygame.Rect(1667, 600, 133, 133),
    pygame.Rect(467, 667, 133, 67),
    pygame.Rect(800, 667, 133, 67),
    pygame.Rect(1267, 667, 67, 133),
    pygame.Rect(467, 733, 67, 600),
    pygame.Rect(867, 733, 67, 133),
    pygame.Rect(1733, 733, 67, 267),
    pygame.Rect(933, 800, 133, 67),
    pygame.Rect(200, 867, 133, 133),
    pygame.Rect(667, 867, 67, 67),
    pygame.Rect(1000, 867, 67, 133),
    pygame.Rect(67, 933, 133, 67),
    pygame.Rect(1067, 933, 667, 67),
    pygame.Rect(800, 1000, 67, 333),
    pygame.Rect(267, 1133, 67, 200),
    pygame.Rect(1067, 1200, 67, 133),
    pygame.Rect(1333, 1200, 67, 133),
    pygame.Rect(1600, 1200, 67, 133),
    pygame.Rect(67, 1267, 200, 67),
    pygame.Rect(333, 1267, 133, 67),
    pygame.Rect(533, 1267, 267, 67),
    pygame.Rect(867, 1267, 200, 67),
    pygame.Rect(1133, 1267, 200, 67),
    pygame.Rect(1400, 1267, 200, 67),
    pygame.Rect(1667, 1267, 267, 67),
]


SALIDA = pygame.Rect(
    667,
    1200,
    67,
    67
)


# Jugador ubicado más hacia el centro del mapa.
JUGADOR_INICIO = (
    1000,
    700
)


ENEMIGOS_INICIO = [
    (220, 800),
    (600, 400),
    (1200, 1100),
]


ORBES_LUZ = [
    (380, 1090),
    (950, 720),
    (1540, 1080),
]


VELOCIDAD_ENEMIGOS = 1.5
