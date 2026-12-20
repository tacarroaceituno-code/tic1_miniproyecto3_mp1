# %%
import importlib
import pygame

pygame.init()
pantalla = pygame.display.set_mode((800, 450))
pygame.display.set_caption("Mi juego")
reloj = pygame.time.Clock()

fuente_titulo = pygame.font.Font(None, 80)
fuente = pygame.font.Font(None, 40)
fuente_chica = pygame.font.Font(None, 28)

niveles = ["nivel1", "nivel2", "nivel3"]
seleccion = 0
mensaje = ""
volumen = 0.5
musica_activa = True
pantalla_completa = False

# Estado de pantalla: "menu" o "instrucciones"
pantalla_actual = "menu"

# Colores
COLOR_FONDO = (20, 20, 40)
COLOR_BOTON = (70, 130, 180)
COLOR_BOTON_HOVER = (100, 160, 220)
COLOR_TEXTO = (255, 255, 255)
COLOR_ACENTO = (255, 220, 80)
COLOR_BARRA = (80, 80, 100)

# Rects de widgets del menú
btn_jugar = pygame.Rect(300, 320, 200, 50)
btn_salir = pygame.Rect(300, 380, 200, 50)
btn_instrucciones = pygame.Rect(300, 260, 200, 50)
combo_nivel = pygame.Rect(300, 140, 200, 40)
slider_vol = pygame.Rect(300, 220, 200, 10)
chk_musica = pygame.Rect(550, 140, 24, 24)
chk_full = pygame.Rect(550, 180, 24, 24)

# Botón volver en pantalla de instrucciones (más pequeño y abajo a la derecha)
btn_volver = pygame.Rect(580, 390, 140, 40)

corriendo = True
while corriendo:
    mouse = pygame.mouse.get_pos()
    mouse_presionado = pygame.mouse.get_pressed()[0]

    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            corriendo = False

        if e.type == pygame.KEYDOWN:
            if pantalla_actual == "menu":
                if e.key == pygame.K_DOWN:
                    seleccion = (seleccion + 1) % len(niveles)
                if e.key == pygame.K_UP:
                    seleccion = (seleccion - 1) % len(niveles)
                if e.key == pygame.K_RETURN:
                    try:
                        modulo = importlib.import_module(niveles[seleccion])
                        resultado = modulo.jugar(pantalla)
                        pygame.display.set_caption("Mi juego")
                        mensaje = "¡Nivel superado!" if resultado == "ganado" else ""
                        if resultado == "salir":
                            corriendo = False
                    except ModuleNotFoundError as error:
                        if error.name == niveles[seleccion]:
                            mensaje = "Ese nivel aún no existe"
                        else:
                            raise
                if e.key == pygame.K_i:
                    pantalla_actual = "instrucciones"
            else:  # pantalla_actual == "instrucciones"
                if e.key == pygame.K_ESCAPE or e.key == pygame.K_RETURN:
                    pantalla_actual = "menu"

        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            if pantalla_actual == "menu":
                if btn_jugar.collidepoint(mouse):
                    try:
                        modulo = importlib.import_module(niveles[seleccion])
                        resultado = modulo.jugar(pantalla)
                        pygame.display.set_caption("Mi juego")
                        mensaje = "¡Nivel superado!" if resultado == "ganado" else ""
                    except ModuleNotFoundError as error:
                        if error.name == niveles[seleccion]:
                            mensaje = "Ese nivel aún no existe"
                        else:
                            raise
                if btn_salir.collidepoint(mouse):
                    corriendo = False
                if btn_instrucciones.collidepoint(mouse):
                    pantalla_actual = "instrucciones"
                if chk_musica.collidepoint(mouse):
                    musica_activa = not musica_activa
                if chk_full.collidepoint(mouse):
                    pantalla_completa = not pantalla_completa
                    if pantalla_completa:
                        pantalla = pygame.display.set_mode((800, 450), pygame.FULLSCREEN)
                    else:
                        pantalla = pygame.display.set_mode((800, 450))
            else:
                if btn_volver.collidepoint(mouse):
                    pantalla_actual = "menu"

    # --- Actualizar slider de volumen (forma simple: clic/arrastre) ---
    if pantalla_actual == "menu":
        slider_area = slider_vol.inflate(0, 20)   # zona de clic un poco más alta
        if mouse_presionado and slider_area.collidepoint(mouse):
            volumen = (mouse[0] - slider_vol.x) / slider_vol.width
            volumen = max(0, min(1, volumen))
            pygame.mixer.music.set_volume(volumen)

        # También con teclas - y + por si acaso
        teclas = pygame.key.get_pressed()
        if teclas[pygame.K_MINUS]:
            volumen = max(0, volumen - 0.01)
            pygame.mixer.music.set_volume(volumen)
        if teclas[pygame.K_EQUALS] or teclas[pygame.K_PLUS]:
            volumen = min(1, volumen + 0.01)
            pygame.mixer.music.set_volume(volumen)

    # --- Dibujo ---
    pantalla.fill(COLOR_FONDO)

    if pantalla_actual == "menu":
        # Título
        titulo = fuente_titulo.render("MI JUEGO", True, COLOR_TEXTO)
        pantalla.blit(titulo, titulo.get_rect(center=(400, 50)))

        # ComboBox nivel
        pygame.draw.rect(pantalla, (50, 50, 80), combo_nivel)
        pygame.draw.rect(pantalla, COLOR_TEXTO, combo_nivel, 2)
        txt_nivel = fuente.render(f"Nivel {seleccion + 1}", True, COLOR_TEXTO)
        pantalla.blit(txt_nivel, txt_nivel.get_rect(center=combo_nivel.center))
        izq = fuente.render("<", True, COLOR_TEXTO)
        der = fuente.render(">", True, COLOR_TEXTO)
        pantalla.blit(izq, (combo_nivel.x + 10, combo_nivel.centery - 18))
        pantalla.blit(der, (combo_nivel.right - 28, combo_nivel.centery - 18))

        # Slider volumen
        pygame.draw.rect(pantalla, COLOR_BARRA, slider_vol)
        tirador_x = slider_vol.x + int(slider_vol.width * volumen)
        pygame.draw.rect(pantalla, (100, 200, 255),
                         pygame.Rect(slider_vol.x, slider_vol.y, tirador_x - slider_vol.x, slider_vol.height))
        pygame.draw.circle(pantalla, COLOR_TEXTO, (tirador_x, slider_vol.centery), 8)
        txt_vol = fuente_chica.render(f"Volumen: {int(volumen * 100)}%", True, COLOR_TEXTO)
        pantalla.blit(txt_vol, (slider_vol.x, slider_vol.y - 25))

        # CheckBox música
        pygame.draw.rect(pantalla, COLOR_TEXTO, chk_musica, 2)
        if musica_activa:
            pygame.draw.rect(pantalla, (100, 255, 100), chk_musica.inflate(-6, -6))
        txt_musica = fuente_chica.render("Música", True, COLOR_TEXTO)
        pantalla.blit(txt_musica, (chk_musica.right + 10, chk_musica.y))

        # CheckBox fullscreen
        pygame.draw.rect(pantalla, COLOR_TEXTO, chk_full, 2)
        if pantalla_completa:
            pygame.draw.rect(pantalla, (100, 255, 100), chk_full.inflate(-6, -6))
        txt_full = fuente_chica.render("Pantalla completa", True, COLOR_TEXTO)
        pantalla.blit(txt_full, (chk_full.right + 10, chk_full.y))

        # Botón Instrucciones
        color_inst = COLOR_BOTON_HOVER if btn_instrucciones.collidepoint(mouse) else COLOR_BOTON
        pygame.draw.rect(pantalla, color_inst, btn_instrucciones)
        pygame.draw.rect(pantalla, COLOR_TEXTO, btn_instrucciones, 2)
        txt_inst = fuente.render("Instrucciones", True, COLOR_TEXTO)
        pantalla.blit(txt_inst, txt_inst.get_rect(center=btn_instrucciones.center))

        # Botón Jugar
        color_jugar = COLOR_BOTON_HOVER if btn_jugar.collidepoint(mouse) else COLOR_BOTON
        pygame.draw.rect(pantalla, color_jugar, btn_jugar)
        pygame.draw.rect(pantalla, COLOR_TEXTO, btn_jugar, 2)
        txt_jugar = fuente.render("Jugar", True, COLOR_TEXTO)
        pantalla.blit(txt_jugar, txt_jugar.get_rect(center=btn_jugar.center))

        # Botón Salir
        color_salir = COLOR_BOTON_HOVER if btn_salir.collidepoint(mouse) else COLOR_BOTON
        pygame.draw.rect(pantalla, color_salir, btn_salir)
        pygame.draw.rect(pantalla, COLOR_TEXTO, btn_salir, 2)
        txt_salir = fuente.render("Salir", True, COLOR_TEXTO)
        pantalla.blit(txt_salir, txt_salir.get_rect(center=btn_salir.center))

        # Mensaje
        if mensaje:
            m = fuente_chica.render(mensaje, True, (120, 220, 120))
            pantalla.blit(m, m.get_rect(center=(400, 105)))

    else:  # pantalla_actual == "instrucciones"
        titulo = fuente_titulo.render("INSTRUCCIONES", True, COLOR_ACENTO)
        pantalla.blit(titulo, titulo.get_rect(center=(400, 45)))

        lineas = [
            "Objetivo: llega a la meta azul en cada nivel.",
            "",
            "En PC (simulación):",
            "  - Flechas o A/D: mover al personaje",
            "  - ESPACIO: saltar",
            "  - Q / E: girar el encoder simulado",
            "  - B: apretar el botón simulado",
            "",
            "En Raspberry Pi:",
            "  - Usa el encoder, botón y LED físicos.",
            "  - LED rojo: jugando",
            "  - LED amarillo: usando el botón",
            "  - LED cian: usando el encoder",
            "  - LED verde: meta alcanzada",
            "",
            "ESC dentro de un nivel: volver al menú.",
        ]

        # Texto más compacto y un poco más a la izquierda
        y = 85
        for linea in lineas:
            color = COLOR_TEXTO if not linea.startswith("  -") else (180, 220, 255)
            t = fuente_chica.render(linea, True, color)
            pantalla.blit(t, (50, y))
            y += 19

        # Botón volver (pequeño, abajo a la derecha, no tapa el texto)
        color_volver = COLOR_BOTON_HOVER if btn_volver.collidepoint(mouse) else COLOR_BOTON
        pygame.draw.rect(pantalla, color_volver, btn_volver)
        pygame.draw.rect(pantalla, COLOR_TEXTO, btn_volver, 2)
        txt_volver = fuente_chica.render("Volver", True, COLOR_TEXTO)
        pantalla.blit(txt_volver, txt_volver.get_rect(center=btn_volver.center))

    pygame.display.flip()
    reloj.tick(60)

pygame.quit()
# %%
