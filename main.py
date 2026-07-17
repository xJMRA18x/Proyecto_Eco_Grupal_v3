import math
import random
import sys
from pathlib import Path

import pygame

from config.settings import *
from entities.enemigo import Enemigo
from entities.jugador import Jugador
from systems.camera import Camera
from systems.menu import (
    dibujar_menu_inicio,
    dibujar_instrucciones
)
from world.niveles import NIVELES


# ==========================================================
# RUTAS
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent

CARPETA_SONIDOS = BASE_DIR / "sounds"
CARPETA_IMAGENES = BASE_DIR / "assets"

RUTA_FONDO_MENU = CARPETA_IMAGENES / "menu_fondo.png"




# ==========================================================
# INICIALIZACIÓN
# ==========================================================

pygame.init()

audio_disponible = True

game_over_sonido = False

try:
    pygame.mixer.init(
        frequency=44100,
        size=-16,
        channels=2,
        buffer=512
    )

    pygame.mixer.set_num_channels(16)

    print(
        "[AUDIO] Mixer iniciado:",
        pygame.mixer.get_init()
    )

except pygame.error as error:
    audio_disponible = False

    print(
        f"[AVISO] Audio no disponible: {error}"
    )


ventana = pygame.display.set_mode(
    (ANCHO, ALTO)
)

pygame.display.set_caption(TITULO)

reloj = pygame.time.Clock()


# ==========================================================
# FONDO DEL MENÚ
# ==========================================================

fondo_menu = None

if RUTA_FONDO_MENU.exists():
    try:
        fondo_menu = pygame.image.load(
            str(RUTA_FONDO_MENU)
        ).convert()

        fondo_menu = pygame.transform.smoothscale(
            fondo_menu,
            (ANCHO, ALTO)
        )

    except pygame.error as error:
        print(
            "[AVISO] No se pudo cargar "
            f"el fondo del menú: {error}"
        )

else:
    print(
        "[AVISO] No existe la imagen: "
        f"{RUTA_FONDO_MENU}"
    )


# ==========================================================
# FUENTES
# ==========================================================

fuente_grande = pygame.font.SysFont(
    "consolas",
    48,
    bold=True
)

fuente_mediana = pygame.font.SysFont(
    "consolas",
    23,
    bold=True
)

fuente_pequena = pygame.font.SysFont(
    "consolas",
    17
)


# ==========================================================
# SONIDOS
# ==========================================================

def cargar_sonido(nombre, volumen):
    if not audio_disponible:
        return None

    ruta = CARPETA_SONIDOS / nombre

    if not ruta.exists():
        print(
            f"[AVISO] Falta el sonido: {ruta}"
        )
        return None

    try:
        sonido = pygame.mixer.Sound(
            str(ruta)
        )

        sonido.set_volume(
            max(
                0.0,
                min(1.0, volumen)
            )
        )

        print(
            f"[AUDIO] Cargado: {nombre}"
        )

        return sonido

    except pygame.error as error:
        print(
            "[AVISO] No se pudo cargar "
            f"{nombre}: {error}"
        )

        return None


def reproducir_sonido(sonido):
    if sonido is None:
        return

    sonido.stop()
    sonido.play()


# Sonidos de pasos
sonidos_pasos = [
    cargar_sonido(
        f"paso{i}.wav",
        VOLUMEN_PASOS
    )
    for i in range(1, 6)
]

sonidos_pasos = [
    sonido
    for sonido in sonidos_pasos
    if sonido is not None
]


# Sonidos del juego
sonido_pulso = cargar_sonido(
    "clap.wav",
    VOLUMEN_PULSO
)

sonido_transicion = cargar_sonido(
    "transicion.mp4",
    0.75
)

# Sonido breve al rebotar una onda contra una pared.
# Si no existe rebote.wav, se utiliza clap.wav a volumen bajo.
sonido_rebote = cargar_sonido(
    "rebote.wav",
    0.22
)

if sonido_rebote is None:
    sonido_rebote = cargar_sonido(
        "clap.wav",
        0.10
    )


# Sonidos del menú
sonido_menu_mover = cargar_sonido(
    "seleccionar.mp3",
    0.65
)

sonido_menu_confirmar = cargar_sonido(
    "menu_confirmar.wav",
    0.80
)


# ==========================================================
# MÚSICA
# ==========================================================

archivos_musica = {
    "menu": CARPETA_SONIDOS / "menu.mp3",
    "ambient": CARPETA_SONIDOS / "ambient.ogg",
    "tension": CARPETA_SONIDOS / "tension.mp3",
    "chase": CARPETA_SONIDOS / "chase.mp3",
    "sonido_game_over": CARPETA_SONIDOS / "dark_final.mp3",
    "sonido_triste": CARPETA_SONIDOS / "grito_final.mpeg"
}

musica_actual = None




def detener_musica(fade_ms=300):
    global musica_actual

    if not audio_disponible:
        return

    try:
        pygame.mixer.music.fadeout(fade_ms)
        musica_actual = None

    except pygame.error as error:
        print(
            f"[AVISO] No se pudo detener la música: {error}"
        )


def cambiar_musica(tipo, fade_ms=500):
    global musica_actual

    if not audio_disponible:
        return

    ruta = archivos_musica.get(tipo)

    if ruta is None:
        print(
            f"[AVISO] Música desconocida: {tipo}"
        )
        return

    if not ruta.exists():
        print(
            f"[AVISO] No existe la música: {ruta}"
        )
        return

    if musica_actual == tipo:
        return

    try:
        pygame.mixer.music.stop()

        pygame.mixer.music.load(
            str(ruta)
        )

        pygame.mixer.music.set_volume(
            max(
                0.0,
                min(1.0, VOLUMEN_MUSICA)
            )
        )

        pygame.mixer.music.play(
            -1,
            fade_ms=fade_ms
        )

        musica_actual = tipo

        print(
            f"[MÚSICA] Reproduciendo: {ruta.name}"
        )

    except pygame.error as error:
        print(
            f"[AVISO] Error de música: {error}"
        )


def actualizar_musica(jugador, enemigos):
    enemigos_activos = [
        enemigo
        for enemigo in enemigos
        if enemigo.activo
    ]

    if not enemigos_activos:
        cambiar_musica("ambient")
        return

    distancia_minima = min(
        enemigo.pos.distance_to(
            jugador.rect.center
        )
        for enemigo in enemigos_activos
    )

    if distancia_minima < 180:
        cambiar_musica("chase")
    else:
        cambiar_musica("tension")


# Música desde que se abre el menú.
cambiar_musica("menu")


# ==========================================================
# CREACIÓN DEL NIVEL
# ==========================================================

def crear_enemigos(nivel):
    return [
        Enemigo(
            x,
            y,
            nivel.VELOCIDAD_ENEMIGOS
        )
        for x, y in nivel.ENEMIGOS_INICIO
    ]


def crear_nivel(indice):
    nivel = NIVELES[indice]

    jugador = Jugador(
        nivel.JUGADOR_INICIO
    )

    enemigos = crear_enemigos(nivel)

    camera = Camera(
        nivel.ANCHO_MAPA,
        nivel.ALTO_MAPA
    )

    camera.actualizar(
        jugador.rect
    )

    return (
        nivel,
        jugador,
        enemigos,
        camera
    )


# ==========================================================
# TEXTO GENERAL
# ==========================================================

def texto_centrado(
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
        center=(
            ANCHO // 2,
            y
        )
    )

    ventana.blit(
        superficie,
        rectangulo
    )


def pantalla_estado(
    titulo,
    subtitulo,
    color
):
    capa = pygame.Surface(
        (ANCHO, ALTO),
        pygame.SRCALPHA
    )

    capa.fill(
        (0, 0, 0, 215)
    )

    ventana.blit(
        capa,
        (0, 0)
    )

    texto_centrado(
        titulo,
        fuente_grande,
        color,
        ALTO // 2 - 45
    )

    texto_centrado(
        subtitulo,
        fuente_mediana,
        GRIS_CLARO,
        ALTO // 2 + 25
    )


# ==========================================================
# TRANSICIÓN ENTRE NIVELES
# ==========================================================

def mostrar_transicion(
    numero_nivel,
    nombre_nivel
):
    # Detener la música anterior para que no se mezcle.
    detener_musica(300)

    # Reproducir el sonido especial de transición.
    reproducir_sonido(
        sonido_transicion
    )

    # 360 fotogramas a 60 FPS son aproximadamente 6 segundos.
    duracion = 360

    mensajes = {
        1: (
            "",
            "Haz ruido para ver. Guarda silencio para sobrevivir."
        ),
        2: (
            "Los enemigos pueden escucharte desde más lejos.",
            "Piensa antes de emitir un pulso."
        ),
        3: (
            "La oscuridad ya sabe que estás aquí.",
            "Cada sonido puede ser el último."
        )
    }

    objetivo, advertencia = mensajes.get(
        numero_nivel,
        (
            "",
            "Escucha. Revela. Sobrevive."
        )
    )

    colores_nivel = {
        1: AZUL_CLARO,
        2: AMARILLO,
        3: ROJO
    }

    color_nivel = colores_nivel.get(
        numero_nivel,
        AZUL_CLARO
    )

    for frame in range(duracion):

        for evento in pygame.event.get():

            if evento.type == pygame.QUIT:
                if sonido_transicion is not None:
                    sonido_transicion.stop()

                return False

            if (
                evento.type == pygame.KEYDOWN
                and evento.key == pygame.K_RETURN
            ):
                if sonido_transicion is not None:
                    sonido_transicion.stop()

                return True

        ventana.fill(NEGRO)

        # Entrada y salida gradual.
        if frame < 40:
            alpha = int(
                frame / 40 * 255
            )

        elif frame > duracion - 40:
            alpha = int(
                (duracion - frame)
                / 40 * 255
            )

        else:
            alpha = 255

        alpha = max(
            0,
            min(255, alpha)
        )

        # Número del nivel.
        texto_nivel = fuente_grande.render(
            f"NIVEL {numero_nivel}",
            True,
            BLANCO
        )

        texto_nivel.set_alpha(alpha)

        ventana.blit(
            texto_nivel,
            texto_nivel.get_rect(
                center=(
                    ANCHO // 2,
                    ALTO // 2 - 150
                )
            )
        )

        # Nombre del nivel escrito progresivamente.
        cantidad_letras = min(
            len(nombre_nivel),
            max(
                0,
                (frame - 35) // 5
            )
        )

        nombre_visible = nombre_nivel[
            :cantidad_letras
        ].upper()

        texto_nombre = fuente_mediana.render(
            nombre_visible,
            True,
            color_nivel
        )

        texto_nombre.set_alpha(alpha)

        ventana.blit(
            texto_nombre,
            texto_nombre.get_rect(
                center=(
                    ANCHO // 2,
                    ALTO // 2 - 85
                )
            )
        )

        # Onda de sonido animada.
        if frame > 55:
            puntos = []

            centro_y = ALTO // 2 - 20
            ancho_onda = 480

            inicio_x = (
                ANCHO // 2
                - ancho_onda // 2
            )

            for x_local in range(
                0,
                ancho_onda,
                8
            ):
                amplitud = (
                    10
                    + 12
                    * abs(
                        math.sin(
                            frame * 0.06
                            + x_local * 0.04
                        )
                    )
                )

                y = (
                    centro_y
                    + math.sin(
                        x_local * 0.08
                        + frame * 0.12
                    )
                    * amplitud
                )

                puntos.append(
                    (
                        inicio_x + x_local,
                        int(y)
                    )
                )

            if len(puntos) > 1:
                pygame.draw.lines(
                    ventana,
                    color_nivel,
                    False,
                    puntos,
                    2
                )

        # Objetivo, solo si contiene texto.
        if frame > 90 and objetivo:
            texto_objetivo = fuente_mediana.render(
                objetivo,
                True,
                BLANCO
            )

            texto_objetivo.set_alpha(alpha)

            ventana.blit(
                texto_objetivo,
                texto_objetivo.get_rect(
                    center=(
                        ANCHO // 2,
                        ALTO // 2 + 60
                    )
                )
            )

        # Advertencia.
        if frame > 130:
            texto_advertencia = fuente_pequena.render(
                advertencia,
                True,
                GRIS_CLARO
            )

            texto_advertencia.set_alpha(alpha)

            ventana.blit(
                texto_advertencia,
                texto_advertencia.get_rect(
                    center=(
                        ANCHO // 2,
                        ALTO // 2 + 110
                    )
                )
            )

        # Texto para saltar la transición.
        texto_saltar = fuente_pequena.render(
            "ENTER para continuar",
            True,
            GRIS_CLARO
        )

        texto_saltar.set_alpha(
            max(
                0,
                alpha // 2
            )
        )

        ventana.blit(
            texto_saltar,
            texto_saltar.get_rect(
                center=(
                    ANCHO // 2,
                    ALTO - 45
                )
            )
        )

        pygame.display.flip()
        reloj.tick(FPS)

    if sonido_transicion is not None:
        sonido_transicion.stop()

    return True


# ==========================================================
# DIBUJAR EL MUNDO
# ==========================================================

def dibujar_mundo(
    nivel,
    jugador,
    enemigos,
    camera
):
    # Pantalla completamente negra.
    ventana.fill(NEGRO)

    # Dibujar ondas y rebotes del sonido.
    jugador.dibujar_ecos(
        ventana,
        camera
    )

    # Dibujar enemigos.
    for enemigo in enemigos:
        enemigo.dibujar(
            ventana,
            camera,
            False
        )

    # Dibujar el punto azul al final.
    jugador.dibujar(
        ventana,
        camera
    )


# ==========================================================
# VARIABLES DEL JUEGO
# ==========================================================

nivel_actual = 0

# Opciones del menú:
# 0 = Jugar
# 1 = Instrucciones
# 2 = Salir
opcion_menu = 0

(
    nivel,
    jugador,
    enemigos,
    camera
) = crear_nivel(
    nivel_actual
)

tiempo_ultimo_paso = 0
ultimo_sonido_rebote = 0

estado = "menu"
running = True


# ==========================================================
# BUCLE PRINCIPAL
# ==========================================================

while running:

    # ======================================================
    # EVENTOS
    # ======================================================

    for evento in pygame.event.get():

        if evento.type == pygame.QUIT:
            running = False

        elif evento.type == pygame.KEYDOWN:
            
            # -----
            if estado == "game_over":

                if evento.key == pygame.K_r:

                    pygame.mixer.stop()
                    pygame.mixer.music.stop()
                    (
                        nivel,
                        jugador,
                        enemigos,
                        camera
                    ) = crear_nivel(
                        nivel_actual
                    )

                    tiempo_ultimo_paso = 0

                    camera.actualizar(
                        jugador.rect
                    )
                    pygame.mixer.music.play()
                    cambiar_musica("ambient")

                    game_over_sonido = False

                    estado = "jugando"
            # -----

            # ==============================================
            # TECLA ESC
            # ==============================================

            if evento.key == pygame.K_ESCAPE:

                if estado == "instrucciones":
                    reproducir_sonido(
                        sonido_menu_confirmar
                    )

                    estado = "menu"
                    opcion_menu = 0

                    cambiar_musica("menu")

                elif estado == "pausa":
                    estado = "jugando"

                    if audio_disponible:
                        pygame.mixer.music.unpause()

                else:
                    running = False

            # ==============================================
            # MENÚ
            # ==============================================

            elif estado == "menu":

                if evento.key in (
                    pygame.K_w,
                    pygame.K_UP
                ):
                    opcion_menu = (
                        opcion_menu - 1
                    ) % 3

                    reproducir_sonido(
                        sonido_menu_mover
                    )

                elif evento.key in (
                    pygame.K_s,
                    pygame.K_DOWN
                ):
                    opcion_menu = (
                        opcion_menu + 1
                    ) % 3

                    reproducir_sonido(
                        sonido_menu_mover
                    )

                elif evento.key == pygame.K_RETURN:
                    reproducir_sonido(
                        sonido_menu_confirmar
                    )

                    # JUGAR
                    if opcion_menu == 0:
                        estado = "jugando"

                        camera.actualizar(
                            jugador.rect
                        )

                        if not mostrar_transicion(
                            nivel_actual + 1,
                            nivel.NOMBRE
                        ):
                            running = False
                        else:
                            cambiar_musica(
                                "ambient"
                            )

                    # INSTRUCCIONES
                    elif opcion_menu == 1:
                        estado = "instrucciones"

                    # SALIR
                    elif opcion_menu == 2:
                        detener_musica(400)
                        running = False

            # ==============================================
            # INSTRUCCIONES
            # ==============================================

            elif estado == "instrucciones":

                if evento.key in (
                    pygame.K_RETURN,
                    pygame.K_BACKSPACE
                ):
                    reproducir_sonido(
                        sonido_menu_confirmar
                    )

                    estado = "menu"
                    opcion_menu = 0

                    cambiar_musica("menu")

            # ==============================================
            # PAUSA
            # ==============================================

            elif evento.key == pygame.K_p:

                if estado == "jugando":
                    estado = "pausa"

                    if audio_disponible:
                        pygame.mixer.music.pause()

                elif estado == "pausa":
                    estado = "jugando"

                    if audio_disponible:
                        pygame.mixer.music.unpause()

            # ==============================================
            # PULSO SONORO
            # ==============================================

            elif (
                estado == "jugando"
                and evento.key == pygame.K_SPACE
            ):
                if jugador.emitir():
                    reproducir_sonido(
                        sonido_pulso
                    )

            # ==============================================
            # GAME OVER
            # ==============================================

            elif estado == "game_over":

                if not game_over_sonido:

                    pygame.mixer.music.stop()

                    pygame.mixer.music.load(
                        str(CARPETA_SONIDOS / "dark_final.mp3")
                    )

                    pygame.mixer.music.set_volume(0.8)
                    pygame.mixer.music.play()

                    reproducir_sonido(sonido_triste)

                    game_over_sonido = True

                dibujar_mundo(
                    nivel,
                    jugador,
                    enemigos,
                    camera
                )

                pantalla_estado(
                    "GAME OVER",
                    "Presiona R para repetir el nivel",
                    ROJO
                )
            # ==============================================
            # REINICIAR DESPUÉS DE GANAR
            # ==============================================

            elif (
                estado == "victoria_final"
                and evento.key == pygame.K_r
            ):
                nivel_actual = 0

                (
                    nivel,
                    jugador,
                    enemigos,
                    camera
                ) = crear_nivel(
                    nivel_actual
                )

                estado = "jugando"

                camera.actualizar(
                    jugador.rect
                )

                if not mostrar_transicion(
                    nivel_actual + 1,
                    nivel.NOMBRE
                ):
                    running = False
                else:
                    cambiar_musica(
                        "ambient"
                    )

    # ======================================================
    # MENÚ
    # ======================================================

    if estado == "menu":
        dibujar_menu_inicio(
            ventana,
            fondo_menu,
            opcion_menu,
            fuente_grande,
            fuente_mediana,
            fuente_pequena
        )

    # ======================================================
    # INSTRUCCIONES
    # ======================================================

    elif estado == "instrucciones":
        dibujar_instrucciones(
            ventana,
            fondo_menu,
            fuente_grande,
            fuente_mediana,
            fuente_pequena
        )

    # ======================================================
    # JUGANDO
    # ======================================================

    elif estado == "jugando":
        
        if game_over_sonido == True:
            pygame.mixer.music.stop()
            pygame.mixer.music.play()

            sonido_ambiente = cargar_sonido(
                    "ambient.ogg",
                    0.8
                )
            # Cargar la música de Game Over
            pygame.mixer.music.load(
                str(CARPETA_SONIDOS / "ambient.ogg")
            )
            # Reproducir efectos
            reproducir_sonido(sonido_ambiente)
            
            game_over_sonido = False

        jugador_se_movio = jugador.mover(
            nivel.PAREDES
        )

        # La cámara sigue al jugador en el mismo fotograma.
        camera.actualizar(
            jugador.rect
        )

        ahora = pygame.time.get_ticks()

        # Pasos del jugador.
        if (
            jugador_se_movio
            and ahora - tiempo_ultimo_paso
            >= INTERVALO_PASOS
        ):
            if sonidos_pasos:
                random.choice(
                    sonidos_pasos
                ).play()

            jugador.emitir_paso()

            tiempo_ultimo_paso = ahora

        # Actualizar ondas de sonido y detectar rebotes.
        hubo_rebote = bool(
            jugador.actualizar_ecos(
                nivel.PAREDES,
                nivel.SALIDA
            )
        )

        ahora = pygame.time.get_ticks()

        # Evita superponer muchos sonidos cuando varias
        # partículas chocan en el mismo instante.
        if (
            hubo_rebote
            and ahora - ultimo_sonido_rebote >= 120
        ):
            #reproducir_sonido(
            #    sonido_rebote
            #)

            ultimo_sonido_rebote = ahora

        # Actualizar enemigos.
        for enemigo in enemigos:

            enemigo.activar_si_eco_cerca(
                jugador.ecos
            )

            enemigo.actualizar(
                jugador.rect.center,
                nivel.PAREDES,
                enemigos
            )

        # Música dinámica:
        # ambiente, tensión o persecución.
        actualizar_musica(
            jugador,
            enemigos
        )

        # Comprobar colisión con enemigos.
        jugador_atrapado = any(
            enemigo.colision_jugador(
                jugador.rect.center
            )
            for enemigo in enemigos
        )

        if jugador_atrapado:
            dano_aplicado = jugador.recibir_dano()

            if dano_aplicado:

                if jugador.vidas <= 0:
                    estado = "game_over"
                    game_over_sonido = False

                    cambiar_musica(
                        "ambient"
                    )

                else:
                    jugador.reaparecer(
                        nivel.JUGADOR_INICIO
                    )

                    enemigos = crear_enemigos(
                        nivel
                    )

                    camera.actualizar(
                        jugador.rect
                    )

                    tiempo_ultimo_paso = (
                        pygame.time.get_ticks()
                    )

                    cambiar_musica(
                        "ambient"
                    )

        # Comprobar salida del nivel.
        elif nivel.SALIDA.colliderect(
            jugador.rect
        ):
            nivel_actual += 1

            if nivel_actual >= len(NIVELES):
                estado = "victoria_final"

                cambiar_musica(
                    "ambient"
                )

            else:
                (
                    nivel,
                    jugador,
                    enemigos,
                    camera
                ) = crear_nivel(
                    nivel_actual
                )

                tiempo_ultimo_paso = 0

                camera.actualizar(
                    jugador.rect
                )

                if not mostrar_transicion(
                    nivel_actual + 1,
                    nivel.NOMBRE
                ):
                    running = False
                else:
                    cambiar_musica(
                        "ambient"
                    )

        dibujar_mundo(
            nivel,
            jugador,
            enemigos,
            camera
        )

    # ======================================================
    # PAUSA
    # ======================================================

    elif estado == "pausa":
        dibujar_mundo(
            nivel,
            jugador,
            enemigos,
            camera
        )

        pantalla_estado(
            "PAUSA",
            "Presiona P para continuar",
            BLANCO
        )

    # ======================================================
    # GAME OVER
    # ======================================================
    
    elif estado == "game_over":
        if not game_over_sonido:
            
            # Efectos de sonido
            sonido_game_over = cargar_sonido(
                "dark_final.mp3",
                0.8
            )

            sonido_triste = cargar_sonido(
                "grito_final.mpeg",
                0.8
            )
            
            # Detener la música del juego
            pygame.mixer.music.stop()

            """         
            # Cargar la música de Game Over
            pygame.mixer.music.load(
                str(CARPETA_SONIDOS / "dark_final.mp3")
            )
            pygame.mixer.music.set_volume(0.6)
            pygame.mixer.music.play()
            """
            # Reproducir efectos
            reproducir_sonido(sonido_game_over)
            reproducir_sonido(sonido_triste)

            game_over_sonido = True
        
        dibujar_mundo(
            nivel,
            jugador,
            enemigos,
            camera
        )

        pantalla_estado(
            "GAME OVER",
            "Presiona R para repetir el nivel",
            ROJO
        )
        
        

    # ======================================================
    # VICTORIA FINAL
    # ======================================================

    elif estado == "victoria_final":
        ventana.fill(NEGRO)

        texto_centrado(
            "ESCAPASTE",
            fuente_grande,
            VERDE,
            ALTO // 2 - 90
        )

        texto_centrado(
            "Completaste los tres niveles",
            fuente_mediana,
            BLANCO,
            ALTO // 2 - 20
        )

        texto_centrado(
            "Presiona R para jugar nuevamente",
            fuente_pequena,
            GRIS_CLARO,
            ALTO // 2 + 100
        )

    pygame.display.flip()
    reloj.tick(FPS) 


if sonido_transicion is not None:
    sonido_transicion.stop()

detener_musica(200)

pygame.quit()
sys.exit()
