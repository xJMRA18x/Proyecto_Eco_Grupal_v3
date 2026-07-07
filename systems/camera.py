import pygame

from config.settings import ANCHO, ALTO


class Camera:

    def __init__(self, mapa_ancho, mapa_alto):
        self.mapa_ancho = mapa_ancho
        self.mapa_alto = mapa_alto

        self.offset = pygame.Vector2(
            0,
            0
        )

    # ======================================================
    # SEGUIR AL JUGADOR
    # ======================================================

    def actualizar(self, objetivo):
        """
        Coloca al jugador en el centro de la pantalla.
        Cerca de los bordes del mapa, la cámara se detiene.
        """
        self.offset.x = (
            objetivo.centerx
            - ANCHO // 2
        )

        self.offset.y = (
            objetivo.centery
            - ALTO // 2
        )
    # ======================================================
    # CONVERTIR RECTÁNGULO
    # ======================================================

    def aplicar_rect(self, rectangulo):
        return rectangulo.move(
            -round(self.offset.x),
            -round(self.offset.y)
        )

    # ======================================================
    # CONVERTIR PUNTO
    # ======================================================

    def aplicar_punto(self, punto):
        return (
            round(
                punto[0] - self.offset.x
            ),
            round(
                punto[1] - self.offset.y
            )
        )

    def reiniciar(self):
        self.offset.update(
            0,
            0
        )