import math

import pygame

from config.settings import (
    ORBE_RADIO,
    AZUL,
    AZUL_CLARO,
    BLANCO
)


class OrbeLuz:
    """Objeto coleccionable que activa una luz temporal."""

    def __init__(self, x, y):
        self.pos = pygame.Vector2(x, y)

        self.rect = pygame.Rect(
            0,
            0,
            ORBE_RADIO * 2,
            ORBE_RADIO * 2
        )

        self.rect.center = (
            round(self.pos.x),
            round(self.pos.y)
        )

        self.recogido = False

    def intentar_recoger(self, jugador_rect):
        if self.recogido:
            return False

        if self.rect.colliderect(jugador_rect):
            self.recogido = True
            return True

        return False

    def dibujar(self, ventana, camera):
        if self.recogido:
            return

        tiempo = pygame.time.get_ticks()

        pulso = (
            math.sin(tiempo / 150)
            + 1
        ) / 2

        radio_exterior = (
            ORBE_RADIO
            + 3
            + int(pulso * 3)
        )

        centro = camera.aplicar_punto(
            self.pos
        )

        pygame.draw.circle(
            ventana,
            AZUL,
            centro,
            radio_exterior,
            1
        )

        pygame.draw.circle(
            ventana,
            AZUL_CLARO,
            centro,
            ORBE_RADIO
        )

        pygame.draw.circle(
            ventana,
            BLANCO,
            centro,
            3
        )