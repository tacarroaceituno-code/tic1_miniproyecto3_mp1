import pygame
import pytmx
from hardware import crear_encoder, crear_led
import numpy as np



def jugar(pantalla):
    reloj = pygame.time.Clock()
    fuente = pygame.font.Font(None, 36)
    fuente_grande = pygame.font.Font(None, 70)

    # --- Imagen del personaje ---
    img_jugador = pygame.image.load("personaje.png").convert_alpha()
    img_jugador = pygame.transform.scale(img_jugador, (32, 48))

    GRAVEDAD = 0.6
    SALTO = -12
    VEL = 5
    PASOS = 20          # pasos de encoder para abrir la puerta

    # --- Cargar mapa de Tiled ---
    tmx_data = pytmx.util_pygame.load_pygame("nivel_2.tmx")
    tile_w = tmx_data.tilewidth
    tile_h = tmx_data.tileheight

    # --- Suelo: capa de patrones llamada "suelo" ---
    plataformas = []
    capa_suelo = tmx_data.get_layer_by_name("suelo")
    for x, y, gid in capa_suelo:
        if gid:
            plataformas.append(
                pygame.Rect(x * tile_w, y * tile_h, tile_w, tile_h)
            )

    # --- Objetos: spawn, zona, puerta, meta ---
    inicio = pygame.Rect(100, 352, 32, 48)
    zona = None
    puerta = None
    meta = None

    for obj in tmx_data.objects:
        r = pygame.Rect(obj.x, obj.y, obj.width, obj.height)
        if obj.name == "inicio":
            inicio = r
        elif obj.name == "encoder_zone":
            zona = r
        elif obj.name == "puerta":
            puerta = r
        elif obj.name == "meta":
            meta = r

    # --- Jugador ---
    jugador = pygame.Rect(inicio.x, inicio.y, 32, 48)
    vel_y = 0
    en_suelo = False
    

    # Puerta: se mueve hacia arriba según el progreso del encoder
    PUERTA_Y_CERRADA = puerta.y if puerta else 200
    RECORRIDO = 200
    progreso = 0.0

    # --- Hardware ---
    encoder = crear_encoder(22,27, max_steps=100)
    led = crear_led(23, 4, 24)
    led.color = (1, 0, 0)          # rojo al empezar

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

            # Encoder: solo mueve la puerta dentro de la zona
            giro = encoder.steps
            encoder.steps = 0
            if zona and jugador.colliderect(zona):
                progreso = float(np.clip(progreso + giro / PASOS, 0, 1))
            if puerta:
                puerta.y = PUERTA_Y_CERRADA - int(RECORRIDO * progreso)
            

            # Sólidos = plataformas + puerta (mientras no esté abierta del todo)
            solidos = plataformas + ([puerta] if puerta and progreso < 1 else [])

            # Colisiones horizontales
            jugador.x += dx
            for p in solidos:
                if jugador.colliderect(p):
                    if dx > 0:
                        jugador.right = p.left
                    if dx < 0:
                        jugador.left = p.right

            # Colisiones verticales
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

            # Meta: LED verde y pausa
            if meta and jugador.colliderect(meta):
                led.color = (0, 1, 0)
                pantalla.fill((30, 30, 50))
                for p in plataformas:
                    pygame.draw.rect(pantalla, (80, 200, 120), p)
                if puerta:
                    pygame.draw.rect(pantalla, (160, 100, 40), puerta)
                if zona:
                    pygame.draw.rect(pantalla, (255, 220, 80), zona, 2)
                pygame.draw.rect(pantalla, (80, 160, 255), meta)
                pygame.draw.rect(pantalla, (240, 80, 80), jugador)
                pygame.display.flip()
                pygame.time.delay(1500)
                return "ganado"

            # Dibujo
            pantalla.fill((30, 30, 50))

            # Dibujar suelo desde el tileset
            for x, y, gid in capa_suelo:
                if gid:
                    img = tmx_data.get_tile_image_by_gid(gid)
                    if img:
                        pantalla.blit(img, (x * tile_w, y * tile_h))

            if puerta:
                pygame.draw.rect(pantalla, (160, 100, 40), puerta)
            if zona:
                pygame.draw.rect(pantalla, (255, 220, 80), zona, 2)
            if meta:
                pygame.draw.rect(pantalla, (80, 160, 255), meta)
            pantalla.blit(img_jugador, jugador)

            pygame.display.flip()
            reloj.tick(60)
    finally:
        led.off()
        led.close()
        encoder.close()


if __name__ == "__main__":      # permite probar el nivel solo
    pygame.init()
    jugar(pygame.display.set_mode((800, 450)))
    pygame.quit()