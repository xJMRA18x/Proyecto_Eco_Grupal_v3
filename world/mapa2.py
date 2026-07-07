import pygame


NOMBRE = "Los túneles"

ANCHO_MAPA = 2000
ALTO_MAPA = 1334


PAREDES = [
    # Bordes
    pygame.Rect(0, 0, 2000, 67),
    pygame.Rect(0, 67, 67, 1267),
    pygame.Rect(1933, 67, 67, 1267),
    pygame.Rect(0, 1267, 2000, 67),

    # Laberinto en forma de serpiente
    pygame.Rect(67, 1050, 1533, 67),
    pygame.Rect(400, 800, 1533, 67),
    pygame.Rect(67, 550, 1533, 67),
    pygame.Rect(400, 300, 1533, 67),

    # Obstáculos pequeños
    pygame.Rect(1750, 1100, 67, 100),
    pygame.Rect(150, 870, 67, 100),
    pygame.Rect(1750, 620, 67, 100),
    pygame.Rect(150, 370, 67, 100),
]


SALIDA = pygame.Rect(110,100,67,67)


JUGADOR_INICIO = (
    120,
    1180
)


ENEMIGOS_INICIO = [
    (1700, 1170),
    (250, 930),
    (1700, 680),
    (250, 430),
]


ORBES_LUZ = [
    (1500, 1170),
    (250, 930),
    (1500, 680),
    (250, 430),
]


VELOCIDAD_ENEMIGOS = 1.7