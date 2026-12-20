# %%
import pygame

try:
    from gpiozero import RotaryEncoder, RGBLED, Button
    from gpiozero.exc import BadPinFactory


except ImportError:
    RotaryEncoder = RGBLED = Button = None

    class BadPinFactory(Exception):
        pass

class BotonFalso:
    """Simula el botón físico: tecla B."""
    @property
    def is_pressed(self):
        return pygame.key.get_pressed()[pygame.K_b]

    def close(self):
        pass


def crear_boton(pin):
    if Button is not None:
        try:
            return Button(pin)
        except BadPinFactory:
            pass
    print("Modo simulación: botón con la tecla B")
    return BotonFalso()

class EncoderFalso:
    """Simula el encoder: tecla E gira a la derecha, tecla Q a la izquierda."""

    def __init__(self):
        self._acum = 0.0

    @property
    def steps(self):
        teclas = pygame.key.get_pressed()
        if teclas[pygame.K_e]:
            self._acum += 0.3
        if teclas[pygame.K_q]:
            self._acum -= 0.3
        return self._acum

    @steps.setter
    def steps(self, valor):
        self._acum = valor

    def close(self):
        pass


class LEDFalso:
    """Simula el LED RGB: muestra el color en la terminal y en el título de la ventana."""

    NOMBRES = {(1, 0, 0): "ROJO", (0, 1, 0): "VERDE",
               (0, 0, 1): "AZUL", (0, 0, 0): "APAGADO"}

    def __init__(self):
        self._color = None
        self.color = (0, 0, 0)

    @property
    def color(self):
        return self._color

    @color.setter
    def color(self, valor):
        valor = tuple(valor)
        if valor != self._color:
            self._color = valor
            nombre = self.NOMBRES.get(valor, str(valor))
            print("LED:", nombre)
            pygame.display.set_caption("LED: " + nombre)

    def off(self):
        self.color = (0, 0, 0)

    def close(self):
        pass


def crear_encoder(clk, dt, max_steps=100):
    if RotaryEncoder is not None:
        try:
            return RotaryEncoder(clk, dt, max_steps=max_steps)
        except BadPinFactory:
            pass                      # no es una Raspberry: se simula
    print("Modo simulación: encoder con las teclas Q y E")
    return EncoderFalso()


def crear_led(red, green, blue, **opciones):
    if RGBLED is not None:
        try:
            return RGBLED(red=red, green=green, blue=blue, **opciones)
        except BadPinFactory:
            pass
    print("Modo simulación: el color del LED se ve en el título de la ventana")
    return LEDFalso()



# %%
