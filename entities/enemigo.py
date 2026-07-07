import math
import random

import pygame


class Enemigo:
    """
    Enemigo controlado mediante una máquina de estados.

    El enemigo NO conoce permanentemente la posición actual
    del jugador. Solo se dirige hacia el origen de los sonidos
    que consigue escuchar.
    """

    # ======================================================
    # ESTADOS DE INTELIGENCIA
    # ======================================================

    DORMIDO = "DORMIDO"
    INVESTIGANDO = "INVESTIGANDO"
    PERSIGUIENDO = "PERSIGUIENDO"
    BUSCANDO = "BUSCANDO"
    REGRESANDO = "REGRESANDO"

    # Cambia a False cuando ya no necesites ver los cambios
    # de estado en la terminal.
    MOSTRAR_ESTADOS_EN_TERMINAL = True

    # ======================================================
    # CONFIGURACIÓN DEL COMPORTAMIENTO
    # ======================================================

    RADIO = 8
    DISTANCIA_SEPARACION = 24
    DISTANCIA_LLEGADA = 24

    # Dos sonidos recientes hacen que el enemigo pase
    # de investigar a perseguir el rastro sonoro.
    SONIDOS_PARA_PERSEGUIR = 3
    VENTANA_RASTREO_MS = 1600

    # Tiempo que permanece revisando la última zona escuchada.
    TIEMPO_BUSQUEDA_MS = 2000

    # Cada cuánto cambia de punto mientras busca.
    INTERVALO_PUNTO_BUSQUEDA_MS = 700

    # Evita procesar muchas partículas pertenecientes
    # a una misma onda como si fueran sonidos diferentes.
    BLOQUEO_MISMO_SONIDO_MS = 1300
    DISTANCIA_MISMO_ORIGEN = 6

    # Multiplicadores de velocidad según el estado.
    VELOCIDAD_INVESTIGAR = 0.85
    VELOCIDAD_PERSEGUIR = 1.05
    VELOCIDAD_BUSCAR = 0.60
    VELOCIDAD_REGRESAR = 0.75

    def __init__(
        self,
        x,
        y,
        velocidad=1.5,
        tiempo_persecucion=900,
        tiempo_visible=250
    ):
        # Posición actual.
        self.pos = pygame.Vector2(
            float(x),
            float(y)
        )

        # Lugar al que regresará después de buscar.
        self.pos_inicial = self.pos.copy()

        self.velocidad = float(
            velocidad
        )

        self.rect = pygame.Rect(
            0,
            0,
            16,
            16
        )

        self.rect.center = (
            round(self.pos.x),
            round(self.pos.y)
        )

        # Estado inicial.
        self.estado = self.DORMIDO
        self.activo = False

        # Objetivo de movimiento actual.
        self.objetivo = self.pos.copy()

        # Memoria sonora.
        self.ultima_posicion_sonido = None
        self.tiempo_ultima_deteccion = -100000
        self.historial_sonidos = []

        # Este parámetro ya era enviado por la versión anterior.
        # Ahora representa cuánto tiempo puede seguir un rastro
        # sin escuchar un sonido nuevo.
        self.tiempo_persecucion = int(
            tiempo_persecucion
        )

        # Control de partículas pertenecientes a la misma onda.
        self.ultimo_origen_escuchado = None
        self.tiempo_ultimo_origen = -100000

        # Control del estado BUSCANDO.
        self.tiempo_inicio_estado = (
            pygame.time.get_ticks()
        )

        self.punto_busqueda = None
        self.tiempo_ultimo_punto_busqueda = 0

        # Visibilidad temporal al ser alcanzado por el eco.
        self.tiempo_visible = int(
            tiempo_visible
        )

        self.visible_hasta = 0

    # ======================================================
    # DETECCIÓN DEL SONIDO
    # ======================================================

    def activar_si_eco_cerca(
        self,
        ecos,
        radio=80
    ):
        """
        Comprueba si una partícula de eco llegó cerca.

        El destino del enemigo será el ORIGEN del sonido,
        no la posición actual del jugador.
        """
        ahora = pygame.time.get_ticks()

        eco_detectado = None
        distancia_menor = float("inf")

        for eco in ecos:
            eco_pos = getattr(
                eco,
                "pos",
                None
            )

            if eco_pos is None:
                continue

            esta_vivo = getattr(
                eco,
                "esta_vivo",
                None
            )

            if (
                callable(esta_vivo)
                and not esta_vivo()
            ):
                continue

            distancia = self.pos.distance_to(
                pygame.Vector2(
                    eco_pos
                )
            )

            if (
                distancia <= radio
                and distancia < distancia_menor
            ):
                distancia_menor = distancia
                eco_detectado = eco

        if eco_detectado is None:
            return False

        origen = pygame.Vector2(
            getattr(
                eco_detectado,
                "origen",
                eco_detectado.pos
            )
        )

        # Varias partículas de una misma onda comparten origen.
        # Solo procesamos esa onda una vez.
        if self._es_el_mismo_sonido(
            origen,
            ahora
        ):
            return False

        self.ultimo_origen_escuchado = (
            origen.copy()
        )

        self.tiempo_ultimo_origen = ahora

        self.ultima_posicion_sonido = (
            origen.copy()
        )

        self.objetivo = origen.copy()

        self.tiempo_ultima_deteccion = ahora

        self.visible_hasta = (
            ahora
            + self.tiempo_visible
        )

        # Guardar únicamente sonidos recientes.
        self.historial_sonidos.append(
            ahora
        )

        self.historial_sonidos = [
            tiempo
            for tiempo in self.historial_sonidos
            if (
                ahora - tiempo
                <= self.VENTANA_RASTREO_MS
            )
        ]

        # Un solo sonido: investiga.
        # Varios sonidos seguidos: sigue el rastro.
        if (
            len(self.historial_sonidos)
            >= self.SONIDOS_PARA_PERSEGUIR
        ):
            self._cambiar_estado(
                self.PERSIGUIENDO
            )

        else:
            self._cambiar_estado(
                self.INVESTIGANDO
            )

        return True

    def _es_el_mismo_sonido(
        self,
        origen,
        ahora
    ):
        if self.ultimo_origen_escuchado is None:
            return False

        mismo_origen = (
            origen.distance_to(
                self.ultimo_origen_escuchado
            )
            <= self.DISTANCIA_MISMO_ORIGEN
        )

        sigue_bloqueado = (
            ahora
            - self.tiempo_ultimo_origen
            < self.BLOQUEO_MISMO_SONIDO_MS
        )

        return (
            mismo_origen
            and sigue_bloqueado
        )

    # ======================================================
    # ACTUALIZACIÓN DE LA MÁQUINA DE ESTADOS
    # ======================================================

    def actualizar(
        self,
        jugador_pos,
        paredes,
        otros_enemigos=None
    ):
        """
        Se mantiene jugador_pos por compatibilidad con main.py,
        pero no se usa para conocer mágicamente al jugador.
        """
        del jugador_pos

        ahora = pygame.time.get_ticks()

        if self.estado == self.DORMIDO:
            self.activo = False
            return

        self.activo = True

        if self.estado == self.INVESTIGANDO:
            llego = self._mover_hacia(
                self.objetivo,
                paredes,
                otros_enemigos,
                self.VELOCIDAD_INVESTIGAR
            )

            if llego:
                self._iniciar_busqueda(
                    paredes
                )

        elif self.estado == self.PERSIGUIENDO:
            tiempo_sin_sonido = (
                ahora
                - self.tiempo_ultima_deteccion
            )

            if (
                tiempo_sin_sonido
                > self.tiempo_persecucion
            ):
                self._iniciar_busqueda(
                    paredes
                )
                return

            self._mover_hacia(
                self.objetivo,
                paredes,
                otros_enemigos,
                self.VELOCIDAD_PERSEGUIR
            )

        elif self.estado == self.BUSCANDO:
            tiempo_buscando = (
                ahora
                - self.tiempo_inicio_estado
            )

            if (
                tiempo_buscando
                >= self.TIEMPO_BUSQUEDA_MS
            ):
                self.objetivo = (
                    self.pos_inicial.copy()
                )

                self._cambiar_estado(
                    self.REGRESANDO
                )
                return

            necesita_otro_punto = (
                self.punto_busqueda is None
                or self.pos.distance_to(
                    self.punto_busqueda
                )
                <= self.DISTANCIA_LLEGADA
                or ahora
                - self.tiempo_ultimo_punto_busqueda
                >= self.INTERVALO_PUNTO_BUSQUEDA_MS
            )

            if necesita_otro_punto:
                self.punto_busqueda = (
                    self._crear_punto_busqueda(
                        paredes
                    )
                )

                self.tiempo_ultimo_punto_busqueda = (
                    ahora
                )

            self._mover_hacia(
                self.punto_busqueda,
                paredes,
                otros_enemigos,
                self.VELOCIDAD_BUSCAR
            )

        elif self.estado == self.REGRESANDO:
            llego = self._mover_hacia(
                self.pos_inicial,
                paredes,
                otros_enemigos,
                self.VELOCIDAD_REGRESAR
            )

            if llego:
                self.pos = (
                    self.pos_inicial.copy()
                )

                self._sincronizar_rect()

                self._cambiar_estado(
                    self.DORMIDO
                )

    # ======================================================
    # CAMBIOS DE ESTADO
    # ======================================================

    def _cambiar_estado(
        self,
        nuevo_estado
    ):
        if self.estado == nuevo_estado:
            return

        estado_anterior = self.estado
        self.estado = nuevo_estado

        self.tiempo_inicio_estado = (
            pygame.time.get_ticks()
        )

        self.activo = (
            nuevo_estado
            != self.DORMIDO
        )

        if nuevo_estado == self.DORMIDO:
            self.objetivo = (
                self.pos_inicial.copy()
            )

            self.ultima_posicion_sonido = None
            self.historial_sonidos.clear()
            self.punto_busqueda = None

        elif nuevo_estado == self.BUSCANDO:
            self.punto_busqueda = None
            self.tiempo_ultimo_punto_busqueda = 0

        elif nuevo_estado == self.REGRESANDO:
            self.objetivo = (
                self.pos_inicial.copy()
            )

        if self.MOSTRAR_ESTADOS_EN_TERMINAL:
            print(
                "[ENEMIGO] "
                f"{estado_anterior} -> "
                f"{nuevo_estado}"
            )

    def _iniciar_busqueda(
        self,
        paredes
    ):
        self._cambiar_estado(
            self.BUSCANDO
        )

        self.punto_busqueda = (
            self._crear_punto_busqueda(
                paredes
            )
        )

        self.tiempo_ultimo_punto_busqueda = (
            pygame.time.get_ticks()
        )

    def _crear_punto_busqueda(
        self,
        paredes
    ):
        centro = (
            self.ultima_posicion_sonido
            if self.ultima_posicion_sonido is not None
            else self.pos
        )

        # Intentar generar un punto que no esté dentro de una pared.
        for _ in range(10):
            angulo = random.uniform(
                0,
                math.tau
            )

            distancia = random.uniform(
                22,
                58
            )

            candidato = (
                pygame.Vector2(
                    centro
                )
                + pygame.Vector2(
                    math.cos(angulo),
                    math.sin(angulo)
                )
                * distancia
            )

            if not any(
                pared.collidepoint(
                    round(candidato.x),
                    round(candidato.y)
                )
                for pared in paredes
            ):
                return candidato

        # Respaldo seguro.
        return pygame.Vector2(
            centro
        )

    # ======================================================
    # MOVIMIENTO
    # ======================================================

    def _mover_hacia(
        self,
        objetivo,
        paredes,
        otros_enemigos,
        multiplicador_velocidad
    ):
        if objetivo is None:
            return True

        objetivo = pygame.Vector2(
            objetivo
        )

        diferencia = (
            objetivo
            - self.pos
        )

        distancia = diferencia.length()

        if distancia <= self.DISTANCIA_LLEGADA:
            return True

        direccion = (
            diferencia / distancia
        )

        separacion = (
            self._calcular_separacion(
                otros_enemigos
            )
        )

        direccion_final = (
            direccion
            + separacion * 1.20
        )

        if direccion_final.length_squared() == 0:
            direccion_final = direccion

        else:
            direccion_final = (
                direccion_final.normalize()
            )

        paso = min(
            self.velocidad
            * multiplicador_velocidad,
            distancia
        )

        movimiento = (
            direccion_final
            * paso
        )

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

        return (
            self.pos.distance_to(
                objetivo
            )
            <= self.DISTANCIA_LLEGADA
        )

    def _calcular_separacion(
        self,
        otros_enemigos
    ):
        fuerza = pygame.Vector2()

        if not otros_enemigos:
            return fuerza

        for otro in otros_enemigos:
            if otro is self:
                continue

            diferencia = (
                self.pos
                - otro.pos
            )

            distancia = (
                diferencia.length()
            )

            if (
                distancia
                >= self.DISTANCIA_SEPARACION
            ):
                continue

            if distancia == 0:
                diferencia = pygame.Vector2(
                    1,
                    0
                )

                distancia = 1

            intensidad = (
                self.DISTANCIA_SEPARACION
                - distancia
            ) / self.DISTANCIA_SEPARACION

            fuerza += (
                diferencia.normalize()
                * intensidad
            )

        return fuerza

    def _mover_eje(
        self,
        dx,
        dy,
        paredes
    ):
        posicion_anterior = (
            self.pos.copy()
        )

        self.pos.x += dx
        self.pos.y += dy

        self._sincronizar_rect()

        if any(
            self.rect.colliderect(
                pared
            )
            for pared in paredes
        ):
            self.pos = posicion_anterior
            self._sincronizar_rect()

    def _sincronizar_rect(self):
        self.rect.center = (
            round(self.pos.x),
            round(self.pos.y)
        )

    # ======================================================
    # DIBUJO DEL ENEMIGO
    # ======================================================

    def dibujar(
        self,
        ventana,
        camera,
        visible_forzado=False
    ):
        """
        Dibuja al enemigo como una figura roja radial.
        Sigue oculto cuando ningún eco lo revela.
        """
        ahora = pygame.time.get_ticks()

        if (
            not visible_forzado
            and ahora > self.visible_hasta
        ):
            return

        x, y = camera.aplicar_punto(
            self.pos
        )

        # El aspecto se vuelve más agresivo al perseguir.
        configuracion = {
            self.DORMIDO: (18, 14, 80),
            self.INVESTIGANDO: (26, 20, 135),
            self.PERSIGUIENDO: (34, 26, 205),
            self.BUSCANDO: (28, 21, 155),
            self.REGRESANDO: (22, 17, 105),
        }

        cantidad_rayos, largo_base, alpha = (
            configuracion.get(
                self.estado,
                (26, 20, 140)
            )
        )

        tamano = 110
        centro = tamano // 2

        efecto = pygame.Surface(
            (tamano, tamano),
            pygame.SRCALPHA
        )

        tiempo = ahora * 0.008

        for indice in range(
            cantidad_rayos
        ):
            angulo = (
                math.tau
                * indice
                / cantidad_rayos
            )

            variacion = (
                0.5
                + 0.5
                * math.sin(
                    tiempo
                    + indice * 1.7
                )
            )

            largo = (
                largo_base
                + 15 * variacion
            )

            inicio = (
                centro
                + math.cos(
                    angulo
                ) * 5,
                centro
                + math.sin(
                    angulo
                ) * 5
            )

            final = (
                centro
                + math.cos(
                    angulo
                ) * largo,
                centro
                + math.sin(
                    angulo
                ) * largo
            )

            pygame.draw.line(
                efecto,
                (
                    255,
                    0,
                    35,
                    alpha
                ),
                inicio,
                final,
                2
            )

        radio_resplandor = (
            21
            if self.estado
            == self.PERSIGUIENDO
            else 17
        )

        pygame.draw.circle(
            efecto,
            (
                255,
                0,
                25,
                55
            ),
            (
                centro,
                centro
            ),
            radio_resplandor
        )

        pygame.draw.circle(
            efecto,
            (
                255,
                35,
                55,
                230
            ),
            (
                centro,
                centro
            ),
            6
        )

        pygame.draw.circle(
            efecto,
            (
                255,
                220,
                220,
                255
            ),
            (
                centro,
                centro
            ),
            2
        )

        ventana.blit(
            efecto,
            efecto.get_rect(
                center=(
                    int(x),
                    int(y)
                )
            )
        )

    # ======================================================
    # COLISIÓN
    # ======================================================

    def colision_jugador(
        self,
        jugador_pos
    ):
        return (
            self.pos.distance_to(
                pygame.Vector2(
                    jugador_pos
                )
            )
            < self.RADIO + 7
        )
