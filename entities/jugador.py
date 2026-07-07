import math

import pygame

from config.settings import *
from entities.eco import Eco


class Jugador:

    def __init__(self, inicio):
        self.rect = pygame.Rect(
            inicio[0],
            inicio[1],
            10,
            10
        )

        self.pos = pygame.Vector2(
            self.rect.center
        )

        self.velocidad = VELOCIDAD_JUGADOR
        self.direccion = pygame.Vector2(0, -1)
        self.en_movimiento = False

        self.ecos = []
        self.impactos = []

        self.ultimo_pulso = -COOLDOWN_PULSO
        self.luz_hasta = 0

        self.vidas = VIDAS_INICIALES
        self.invulnerable_hasta = 0

        # El jugador se representa con huellas.
        self.huellas = []
        self.lado_huella = 1
        self.duracion_huella = 3500
        self.max_huellas = 24

        # Dejar una primera marca en la posición inicial.
        self._registrar_huella()

    # ======================================================
    # MOVIMIENTO
    # ======================================================

    def mover(self, paredes):
        teclas = pygame.key.get_pressed()
        direccion = pygame.Vector2(0, 0)

        if teclas[pygame.K_w] or teclas[pygame.K_UP]:
            direccion.y -= 1

        if teclas[pygame.K_s] or teclas[pygame.K_DOWN]:
            direccion.y += 1

        if teclas[pygame.K_a] or teclas[pygame.K_LEFT]:
            direccion.x -= 1

        if teclas[pygame.K_d] or teclas[pygame.K_RIGHT]:
            direccion.x += 1

        if direccion.length_squared() == 0:
            self.en_movimiento = False
            return False

        direccion = direccion.normalize()
        self.direccion = direccion.copy()
        self.en_movimiento = True

        movimiento = (
            direccion
            * self.velocidad
        )

        posicion_anterior = self.pos.copy()

        self._mover_eje(
            movimiento.x,
            0,
            paredes
        )

        self._mover_eje(
            0,
            movimiento.y,
            paredes
        )

        se_movio = (
            self.pos.distance_to(
                posicion_anterior
            ) > 0
        )

        if not se_movio:
            self.en_movimiento = False

        return se_movio

    def _mover_eje(
        self,
        dx,
        dy,
        paredes
    ):
        self.pos.x += dx
        self.pos.y += dy
        self._sincronizar_rect()

        for pared in paredes:
            if not self.rect.colliderect(pared):
                continue

            if dx > 0:
                self.rect.right = pared.left
            elif dx < 0:
                self.rect.left = pared.right

            if dy > 0:
                self.rect.bottom = pared.top
            elif dy < 0:
                self.rect.top = pared.bottom

            self.pos.update(
                self.rect.center
            )
            break

    def _sincronizar_rect(self):
        self.rect.center = (
            round(self.pos.x),
            round(self.pos.y)
        )

    # ======================================================
    # HUELLAS DEL JUGADOR
    # ======================================================

    def _registrar_huella(self):
        direccion = pygame.Vector2(
            self.direccion
        )

        if direccion.length_squared() == 0:
            direccion = pygame.Vector2(0, -1)
        else:
            direccion = direccion.normalize()

        perpendicular = pygame.Vector2(
            -direccion.y,
            direccion.x
        )

        posicion = (
            pygame.Vector2(
                self.rect.center
            )
            + perpendicular
            * 4
            * self.lado_huella
            - direccion * 2
        )

        self.huellas.append({
            "pos": posicion,
            "direccion": direccion,
            "lado": self.lado_huella,
            "tiempo": pygame.time.get_ticks()
        })

        self.lado_huella *= -1

        if len(self.huellas) > self.max_huellas:
            self.huellas.pop(0)

    def _dibujar_huellas(
        self,
        ventana,
        camera
    ):
        ahora = pygame.time.get_ticks()
        activas = []

        for huella in self.huellas:
            edad = (
                ahora
                - huella["tiempo"]
            )

            if edad >= self.duracion_huella:
                continue

            activas.append(huella)

            factor = max(
                0.0,
                1.0
                - edad
                / self.duracion_huella
            )

            alpha = int(
                255
                * factor
            )

            marca = pygame.Surface(
                (24, 16),
                pygame.SRCALPHA
            )

            # Talón y planta.
            pygame.draw.ellipse(
                marca,
                (
                    255,
                    255,
                    255,
                    alpha
                ),
                (4, 6, 10, 6)
            )

            # Punta del pie.
            pygame.draw.ellipse(
                marca,
                (
                    255,
                    255,
                    255,
                    alpha
                ),
                (13, 3, 7, 6)
            )

            direccion = huella[
                "direccion"
            ]

            angulo = (
                -math.degrees(
                    math.atan2(
                        direccion.y,
                        direccion.x
                    )
                ) +180  # Corrección del sentido del pie
            )

            marca = pygame.transform.rotate(
                marca,
                angulo
            )

            x, y = camera.aplicar_punto(
                huella["pos"]
            )

            ventana.blit(
                marca,
                marca.get_rect(
                    center=(
                        int(x),
                        int(y)
                    )
                )
            )

        self.huellas = activas

    def dibujar(
        self,
        ventana,
        camera
    ):
        """
        El jugador ya no se dibuja como punto o silueta.
        Su posición se reconoce por las huellas luminosas.
        """
        self._dibujar_huellas(
            ventana,
            camera
        )

    # ======================================================
    # PULSO FUERTE
    # ======================================================

    def emitir(self):
        ahora = pygame.time.get_ticks()

        if (
            ahora
            - self.ultimo_pulso
            < COOLDOWN_PULSO
        ):
            return False

        self.ultimo_pulso = ahora

        self._crear_onda(
            ECO_FUERTE_CANTIDAD,
            ECO_FUERTE_VELOCIDAD,
            ECO_FUERTE_VIDA,
            ECO_FUERTE_DESGASTE
        )

        return True

    # ======================================================
    # ECO DE LOS PASOS
    # ======================================================

    def emitir_paso(self):
        self._crear_onda(
            ECO_PASO_CANTIDAD,
            ECO_PASO_VELOCIDAD,
            ECO_PASO_VIDA,
            ECO_PASO_DESGASTE
        )

        self._registrar_huella()

    def _crear_onda(
        self,
        cantidad,
        velocidad,
        vida,
        desgaste
    ):
        espacio = (
            MAX_ECOS
            - len(self.ecos)
        )

        if espacio <= 0:
            return

        cantidad = min(
            cantidad,
            espacio
        )

        for i in range(cantidad):
            angulo = (
                math.tau
                * i
                / cantidad
            )

            self.ecos.append(
                Eco(
                    self.rect.centerx,
                    self.rect.centery,
                    angulo,
                    velocidad,
                    vida,
                    desgaste
                )
            )

    # ======================================================
    # LUZ TEMPORAL
    # ======================================================

    def activar_luz(
        self,
        duracion=DURACION_LUZ_MS
    ):
        ahora = pygame.time.get_ticks()
        inicio = max(
            ahora,
            self.luz_hasta
        )
        self.luz_hasta = (
            inicio + duracion
        )

    def tiene_luz(self):
        return (
            pygame.time.get_ticks()
            < self.luz_hasta
        )

    def tiempo_luz_restante(self):
        restante = (
            self.luz_hasta
            - pygame.time.get_ticks()
        )

        return max(
            0,
            restante / 1000
        )

    # ======================================================
    # ACTUALIZAR ECOS
    # ======================================================

    def actualizar_ecos(
        self,
        paredes,
        salida
    ):
        self._actualizar_impactos()
        hubo_rebote = False

        for eco in self.ecos[:]:
            eco.actualizar()

            if not eco.esta_vivo():
                self.ecos.remove(eco)
                continue

            punto = (
                round(eco.pos.x),
                round(eco.pos.y)
            )

            pared_impactada = None

            for pared in paredes:
                if pared.collidepoint(
                    punto
                ):
                    pared_impactada = pared
                    break

            if pared_impactada is not None:
                self._crear_impacto(
                    eco.pos,
                    BLANCO
                )

                if eco.rebotar_en_pared(
                    pared_impactada
                ):
                    hubo_rebote = True

            elif salida.collidepoint(
                punto
            ):
                self._crear_impacto(
                    eco.pos,
                    AZUL_CLARO
                )
                eco.desaparecer()

            if (
                not eco.esta_vivo()
                and eco in self.ecos
            ):
                self.ecos.remove(eco)

        return hubo_rebote

    # ======================================================
    # IMPACTOS
    # ======================================================

    def _crear_impacto(
        self,
        posicion,
        color
    ):
        self.impactos.append({
            "pos": pygame.Vector2(
                posicion
            ),
            "vida": 255,
            "color": color
        })

        if len(self.impactos) > 600:
            self.impactos.pop(0)

    def _actualizar_impactos(self):
        for impacto in self.impactos[:]:
            impacto["vida"] -= 12

            if impacto["vida"] <= 0:
                self.impactos.remove(
                    impacto
                )

    # ======================================================
    # DIBUJAR ECOS
    # ======================================================

    def dibujar_ecos(
        self,
        ventana,
        camera
    ):
        for eco in self.ecos:
            if not eco.esta_vivo():
                continue

            intensidad = eco.intensidad()
            historial = getattr(
                eco,
                "historial",
                [
                    eco.anterior,
                    eco.pos
                ]
            )

            puntos = [
                camera.aplicar_punto(
                    posicion
                )
                for posicion in historial
            ]

            total = len(puntos)

            if total > 1:
                for indice in range(
                    1,
                    total
                ):
                    factor = (
                        indice
                        / total
                    )

                    brillo = int(
                        intensidad
                        * factor
                    )

                    color = (
                        brillo,
                        brillo,
                        brillo
                    )

                    pygame.draw.line(
                        ventana,
                        color,
                        puntos[indice - 1],
                        puntos[indice],
                        2
                    )

            color_actual = (
                intensidad,
                intensidad,
                intensidad
            )

            pygame.draw.circle(
                ventana,
                color_actual,
                camera.aplicar_punto(
                    eco.pos
                ),
                2
            )

        for impacto in self.impactos:
            intensidad = max(
                0,
                min(
                    255,
                    impacto["vida"]
                )
            )

            factor = (
                intensidad / 255
            )

            color_base = impacto[
                "color"
            ]

            color = (
                int(
                    color_base[0]
                    * factor
                ),
                int(
                    color_base[1]
                    * factor
                ),
                int(
                    color_base[2]
                    * factor
                )
            )

            pygame.draw.circle(
                ventana,
                color,
                camera.aplicar_punto(
                    impacto["pos"]
                ),
                3
            )

    # ======================================================
    # ESTADO, VIDAS Y DAÑO
    # ======================================================

    def pulso_disponible(self):
        return (
            pygame.time.get_ticks()
            - self.ultimo_pulso
            >= COOLDOWN_PULSO
        )

    def recibir_dano(self):
        ahora = pygame.time.get_ticks()

        if ahora < self.invulnerable_hasta:
            return False

        self.vidas -= 1

        self.invulnerable_hasta = (
            ahora
            + INVULNERABILIDAD_MS
        )

        return True

    def esta_invulnerable(self):
        return (
            pygame.time.get_ticks()
            < self.invulnerable_hasta
        )

    def reaparecer(self, inicio):
        self.rect.topleft = inicio

        self.pos.update(
            self.rect.center
        )

        self.ecos.clear()
        self.impactos.clear()
        self.huellas.clear()

        self.luz_hasta = 0
        self.en_movimiento = False
        self._registrar_huella()

    def debe_dibujarse(self):
        if not self.esta_invulnerable():
            return True

        return (
            pygame.time.get_ticks()
            // 120
        ) % 2 == 0
