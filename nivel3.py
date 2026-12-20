# %%
import pygame
import pytmx
from hardware import crear_encoder, crear_led, crear_boton

img_jugador = pygame.image.load("personaje.png").convert_alpha()
img_jugador = pygame.transform.scale(img_jugador, (32, 48))

def jugar(pantalla):
    reloj = pygame.time.Clock()

    GRAVEDAD = 0.6
    SALTO = -12
    VEL = 5

    # --- Cargar mapa de Tiled ---
    tmx_data = pytmx.util_pygame.load_pygame("nivel_3.tmx")
    tile_w = tmx_data.tilewidth
    tile_h = tmx_data.tileheight

    # --- Suelo ---
    plataformas = []
    capa_suelo = tmx_data.get_layer_by_name("suelo")
    for x, y, gid in capa_suelo:
        if gid:
            plataformas.append(
                pygame.Rect(x * tile_w, y * tile_h, tile_w, tile_h)
            )

    # --- Objetos ---
    spawn = pygame.Rect(100, 352, 32, 48)
    meta = None
    ascensor = None
    zona_ascensor = None
    plataforma_movil = None
    zona_movil = None

    for obj in tmx_data.objects:
        r = pygame.Rect(obj.x, obj.y, obj.width, obj.height)
        if obj.name == "spawn":
            spawn = r
        elif obj.name == "meta":
            meta = r
        elif obj.name == "ascensor":
            ascensor = r
        elif obj.name == "zona_ascensor":
            zona_ascensor = r
        elif obj.name == "plataforma_movil":
            plataforma_movil = r
        elif obj.name == "zona_movil":
            zona_movil = r

    # --- Jugador ---
    jugador = pygame.Rect(spawn.x, spawn.y, 32, 48)
    vel_y = 0
    en_suelo = False

    # --- Ascensor vertical ---
    if ascensor:
        ASCENSOR_Y_INICIO = ascensor.y
        ASCENSOR_RECORRIDO = 200      # cuántos px sube
        ascensor_progreso = 0.0
        PASOS_ASCENSOR = 20           # pasos de encoder para subir todo
    else:
        ASCENSOR_Y_INICIO = 0
        ASCENSOR_RECORRIDO = 0
        ascensor_progreso = 0.0
        PASOS_ASCENSOR = 20

    # --- Plataforma horizontal ---
    PLAT_X_INICIO = 600


    if plataforma_movil:
        PLAT_X_INICIO = 600
        PLAT_RECORRIDO = 500         # cuántos px se mueve hacia los lados
        plat_progreso = 0.0
        PASOS_PLAT = 60               # pasos de encoder para moverla toda
    else:
        PLAT_X_INICIO = 0
        PLAT_RECORRIDO = 0
        plat_progreso = 0.0
        PASOS_PLAT = 60

    # --- Hardware ---
    encoder = crear_encoder(22, 27, max_steps=100)
    led = crear_led(23, 4, 24)
    led.color = (1, 0, 0)   # rojo al empezar
    boton = crear_boton(3)

    try:
        while True:
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    return "salir"
                if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                    return "menu"

            teclas = pygame.key.get_pressed()
            dx = (teclas[pygame.K_RIGHT] - teclas[pygame.K_LEFT]) * VEL

            if teclas[pygame.K_SPACE] and en_suelo:
                vel_y = SALTO

            # --- Leer encoder ---
            giro = encoder.steps
            encoder.steps = 0

            # --- Ascensor: gira encoder dentro de zona_ascensor ---
            if ascensor and zona_ascensor and jugador.colliderect(zona_ascensor):
                if boton.is_pressed:
                    ascensor_progreso += 0.01   # sube suave mientras apretas
                    ascensor_progreso = max(0, min(1, ascensor_progreso))
                    led.color = (1, 1, 0)       # amarillo mientras se usa
                else:
                    led.color = (1, 0, 0)
            else:
                # Si no está en la zona, el LED vuelve a rojo si no está en zona_movil
                if not (plataforma_movil and zona_movil and jugador.colliderect(zona_movil)):
                    led.color = (1, 0, 0)

            # Aplicar posición del ascensor
            if ascensor:
                y_anterior = ascensor.y
                ascensor.y = ASCENSOR_Y_INICIO - int(ASCENSOR_RECORRIDO * ascensor_progreso)

                # Mover al jugador si está encima del ascensor
                if jugador.colliderect(ascensor):
                    if abs(jugador.bottom - y_anterior) < 5:
                        jugador.y += ascensor.y - y_anterior

            # --- Plataforma horizontal: gira encoder dentro de zona_movil ---
            if plataforma_movil and zona_movil and jugador.colliderect(zona_movil):
                plat_progreso += giro / PASOS_PLAT
                plat_progreso = max(0, min(1, plat_progreso))
                led.color = (0, 1, 1)   # cian mientras se usa

            # Aplicar posición de la plataforma horizontal
            if plataforma_movil:
                x_anterior = plataforma_movil.x
                plataforma_movil.x = PLAT_X_INICIO - int(PLAT_RECORRIDO * plat_progreso)

                # Mover al jugador si está encima de la plataforma
                if jugador.colliderect(plataforma_movil):
                    if abs(jugador.bottom - plataforma_movil.top) < 15:
                        jugador.x += plataforma_movil.x - x_anterior

            # --- Sólidos ---
            solidos = plataformas[:]
            if ascensor:
                solidos.append(ascensor)
            if plataforma_movil:
                solidos.append(plataforma_movil)

            # --- Colisiones horizontales ---
            jugador.x += dx
            for p in solidos:
                if jugador.colliderect(p):
                    if dx > 0:
                        jugador.right = p.left
                    if dx < 0:
                        jugador.left = p.right

            # --- Colisiones verticales ---
            vel_y += GRAVEDAD
            jugador.y += vel_y
            en_suelo = False
            for p in solidos:
                if jugador.colliderect(p):
                    if vel_y > 0:
                        jugador.bottom = p.top
                        en_suelo = True
                    elif vel_y < 0:
                        jugador.top = p.bottom
                    vel_y = 0

            if plataforma_movil and en_suelo:
                if jugador.bottom == plataforma_movil.top:
                    jugador.x += plataforma_movil.x - x_anterior

            # --- LED según estado ---
            if ascensor_progreso >= 1 and (not plataforma_movil or plat_progreso >= 1):
                led.color = (0, 1, 0)   # verde = todo listo
            elif not (ascensor and zona_ascensor and jugador.colliderect(zona_ascensor)) \
                 and not (plataforma_movil and zona_movil and jugador.colliderect(zona_movil)):
                led.color = (1, 0, 0)   # rojo = sin usar

            # --- Meta ---
            if meta and jugador.colliderect(meta):
                led.color = (0, 1, 0)
                pantalla.fill((30, 30, 50))
                for p in plataformas:
                    pygame.draw.rect(pantalla, (80, 200, 120), p)
                if ascensor:
                    pygame.draw.rect(pantalla, (200, 150, 60), ascensor)
                if plataforma_movil:
                    pygame.draw.rect(pantalla, (60, 150, 200), plataforma_movil)
                pygame.draw.rect(pantalla, (80, 160, 255), meta)
                pantalla.blit(img_jugador, jugador)
                pygame.display.flip()
                pygame.time.delay(1500)
                return "ganado"

            # --- Dibujo ---
            pantalla.fill((30, 30, 50))


            for x, y, gid in capa_suelo:
                if gid:
                    img = tmx_data.get_tile_image_by_gid(gid)
                    if img:
                        pantalla.blit(img, (x * tile_w, y * tile_h))

            # Zonas (marcos de color)
            if zona_ascensor:
                pygame.draw.rect(pantalla, (255, 220, 80), zona_ascensor, 2)
            if zona_movil:
                pygame.draw.rect(pantalla, (0, 200, 200), zona_movil, 2)

            # Plataformas móviles
            if ascensor:
                pygame.draw.rect(pantalla, (200, 150, 60), ascensor)
            if plataforma_movil:
                pygame.draw.rect(pantalla, (60, 150, 200), plataforma_movil)

            if meta:
                pygame.draw.rect(pantalla, (80, 160, 255), meta)
            pantalla.blit(img_jugador, jugador)

            pygame.display.flip()
            reloj.tick(60)
    finally:
        led.off()
        led.close()
        encoder.close()


if __name__ == "__main__":
    pygame.init()
    jugar(pygame.display.set_mode((800, 450)))
    pygame.quit()
# %%
