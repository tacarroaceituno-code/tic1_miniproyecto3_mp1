# %%
import pygame
from hardware import crear_encoder, crear_led

img_jugador = pygame.image.load("personaje.png").convert_alpha()
img_jugador = pygame.transform.scale(img_jugador, (32, 48))

def jugar(pantalla):
    reloj = pygame.time.Clock()

    GRAVEDAD = 0.6
    SALTO = -12
    VEL = 5
    PASOS = 20

    jugador = pygame.Rect(100, 352, 32, 48)
    vel_y = 0
    en_suelo = False

    plataforma = [
        pygame.Rect(0, 400, 800, 50),
        pygame.Rect(250, 320, 150, 20),
        pygame.Rect(500, 240, 150, 20),
        pygame.Rect(20, 160, 180, 20),
        pygame.Rect(120, 240, 100, 20),
    ]

    zona = pygame.Rect(20, 112, 180, 48)

    puerta = pygame.Rect(700, 200, 20, 200)
    PUERTA_Y_CERRADA = 200
    RECORRIDO = 200
    progreso = 0.0

    meta = pygame.Rect(760, 352, 30, 48)

    solidos = plataforma + [puerta]

    # Encoder: CLK=GPIO22, DT=GPIO27
    encoder = crear_encoder(22, 27, max_steps=100)
    # LED RGB: rojo=GPIO17, verde=GPIO18, azul=GPIO24
    # Si tu LED es de ánodo común: crear_led(17, 18, 24, active_high=False)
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
            if jugador.colliderect(zona):
                progreso += giro / PASOS
                progreso = max(0, min(1, progreso))
            puerta.y = PUERTA_Y_CERRADA - int(RECORRIDO * progreso)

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

            # Meta: LED verde y pausa para que se note
            if jugador.colliderect(meta):
                led.color = (0, 1, 0)
                pantalla.fill((30, 30, 50))
                for p in plataforma:
                    pygame.draw.rect(pantalla, (80, 200, 120), p)
                pygame.draw.rect(pantalla, (160, 100, 40), puerta)
                pygame.draw.rect(pantalla, (255, 220, 80), zona, 2)
                pygame.draw.rect(pantalla, (80, 160, 255), meta)
                pantalla.blit(img_jugador, jugador)
                pygame.display.flip()
                pygame.time.delay(1500)
                return "ganado"

            # Dibujo
            pantalla.fill((30, 30, 50))
            for p in plataforma:
                pygame.draw.rect(pantalla, (80, 200, 120), p)
            pygame.draw.rect(pantalla, (160, 100, 40), puerta)
            pygame.draw.rect(pantalla, (255, 220, 80), zona, 2)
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


# %%
