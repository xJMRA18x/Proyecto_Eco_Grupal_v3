import math

import pygame


class Eco:
    """Partícula que forma parte de una onda de ecolocalización."""

    def __init__(
        self,
        x,
        y,
        angulo,
        velocidad=6,
        vida_inicial=255,
        desgaste=4
    ):
        self.pos = pygame.Vector2(float(x), float(y))
        self.anterior = self.pos.copy()
        self.origen = self.pos.copy()

        self.angulo = angulo
        self.velocidad = float(velocidad)

        self.vel = pygame.Vector2(
            math.cos(angulo),
            math.sin(angulo)
        ) * self.velocidad

        self.vida_inicial = float(vida_inicial)
        self.vida = float(vida_inicial)
        self.desgaste = float(desgaste)

        self.distancia_recorrida = 0.0
        self.activo = True

        # Historial visual de la trayectoria.
        self.historial = [self.pos.copy()]
        self.max_historial = 18

        # Cada partícula rebota una sola vez para evitar
        # que permanezca atrapada o consuma demasiados recursos.
        self.rebotes = 0
        self.max_rebotes = 1

    def actualizar(self, dt=1.0):
        if not self.activo:
            return

        self.anterior = self.pos.copy()

        desplazamiento = self.vel * dt
        self.pos += desplazamiento
        self.distancia_recorrida += desplazamiento.length()

        self.historial.append(self.pos.copy())

        if len(self.historial) > self.max_historial:
            self.historial.pop(0)

        self.vida -= self.desgaste * dt

        if self.vida <= 0:
            self.desaparecer()

    def rebotar_en_pared(self, pared):
        """
        Refleja la velocidad según el lado de la pared que fue tocado.
        Retorna True solamente cuando se realizó un rebote.
        """
        if not self.activo:
            return False

        if self.rebotes >= self.max_rebotes:
            self.desaparecer()
            return False

        rebote_x = False
        rebote_y = False

        # Detectar desde qué lado entró la partícula.
        if (
            self.anterior.x < pared.left
            and self.pos.x >= pared.left
        ):
            self.vel.x = -abs(self.vel.x)
            rebote_x = True

        elif (
            self.anterior.x > pared.right
            and self.pos.x <= pared.right
        ):
            self.vel.x = abs(self.vel.x)
            rebote_x = True

        if (
            self.anterior.y < pared.top
            and self.pos.y >= pared.top
        ):
            self.vel.y = -abs(self.vel.y)
            rebote_y = True

        elif (
            self.anterior.y > pared.bottom
            and self.pos.y <= pared.bottom
        ):
            self.vel.y = abs(self.vel.y)
            rebote_y = True

        # Respaldo para impactos de esquina o partículas
        # que avanzaron varios píxeles dentro de la pared.
        if not rebote_x and not rebote_y:
            distancias = {
                "izquierda": abs(self.pos.x - pared.left),
                "derecha": abs(pared.right - self.pos.x),
                "arriba": abs(self.pos.y - pared.top),
                "abajo": abs(pared.bottom - self.pos.y),
            }

            lado = min(
                distancias,
                key=distancias.get
            )

            if lado == "izquierda":
                self.vel.x = -abs(self.vel.x)
            elif lado == "derecha":
                self.vel.x = abs(self.vel.x)
            elif lado == "arriba":
                self.vel.y = -abs(self.vel.y)
            else:
                self.vel.y = abs(self.vel.y)

        # Volver a la posición anterior y separarse un poco
        # para no volver a colisionar en el siguiente fotograma.
        self.pos = self.anterior.copy()

        if self.vel.length_squared() > 0:
            self.pos += self.vel.normalize() * 2.0

        self.rebotes += 1

        # El rebote pierde energía.
        self.vida *= 0.58

        self.historial.append(self.pos.copy())

        if len(self.historial) > self.max_historial:
            self.historial.pop(0)

        if self.vida <= 0:
            self.desaparecer()
            return False

        return True

    def desaparecer(self):
        self.vida = 0
        self.activo = False

    def reducir_vida(self, cantidad):
        self.vida = max(
            0,
            self.vida - cantidad
        )

        if self.vida == 0:
            self.activo = False

    def cambiar_direccion(self, nueva_direccion):
        direccion = pygame.Vector2(
            nueva_direccion
        )

        if direccion.length_squared() == 0:
            return

        self.vel = (
            direccion.normalize()
            * self.velocidad
        )

        self.angulo = math.atan2(
            self.vel.y,
            self.vel.x
        )

    def intensidad(self):
        return max(
            0,
            min(
                255,
                int(self.vida)
            )
        )

    def esta_vivo(self):
        return (
            self.activo
            and self.vida > 0
        )
