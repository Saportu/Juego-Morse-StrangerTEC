import pygame  # importa pygame para crear la ventana, dibujar y capturar teclas
import random  # random para elegir una frase al azar de la lista
import time    # time para medir cuánto tiempo se mantiene presionada una tecla
from difflib import SequenceMatcher  # SequenceMatcher para comparar textos de forma inteligente # se consulto con AI como solucion a problema de puntaje

# Diccionario que relaciona cada letra/número con su código Morse
diccionario_morse = {'A': '.-', 'B': '-...', 'C': '-.-.', 'D': '-..', 'E': '.', 'F': '..-.',
 'G': '--.', 'H': '....', 'I': '..', 'J': '.---', 'K': '-.-', 'L': '.-..',
 'M': '--', 'N': '-.', 'O': '---', 'P': '.--.', 'Q': '--.-', 'R': '.-.',
 'S': '...', 'T': '-', 'U': '..-', 'V': '...-', 'W': '.--', 'X': '-..-',
 'Y': '-.--', 'Z': '--..', '1': '.----', '2': '..---', '3': '...--',
 '4': '....-', '5': '.....', '6': '-....', '7': '--...', '8': '---..',
 '9': '----.', '0': '-----', ' ': '/', '+': '.-.-.', '-': '-....-'}

pygame.init()  # inicia todos los módulos de pygame

# Colores en formato RGB #valores consultados con AI
BLANCO   = (255, 255, 255)
NEGRO    = (0,   0,   0)
VERDE    = (0,   200, 0)
ROJO     = (255, 60,  60)
AMARILLO = (255, 220, 0)   # color del Jugador A
AZUL     = (80,  140, 255) # color del Jugador B
GRIS     = (160, 160, 160)
GRIS_OSC = (60,  60,  60)

ANCHO, ALTO = 800, 600  # tamaño de la ventana en píxeles
pantalla = pygame.display.set_mode((ANCHO, ALTO))           # crea la ventana
pygame.display.set_caption("StrangerTEC Morse Translator")  # título de la ventana
fuente_pequena = pygame.font.SysFont("Arial", 22)           # fuente para instrucciones
fuente_mediana = pygame.font.SysFont("Arial", 30)           # fuente para datos secundarios
fuente_grande  = pygame.font.SysFont("Arial", 48)           # fuente para datos principales
fuente_titulo  = pygame.font.SysFont("Arial", 32, bold=True)# negrita para títulos

# Frases posibles para la ronda
frases = ["SOS", "SI", "NO", "HOLA", "PYTHON", "MAQUETA", "MORSE", "LUZ", "GUI", "PICO"]

unidad_tiempo = 0.2  # duración base en segundos para punto/raya

def dibujar_texto(texto, fuente, color, x, y):
    #Dibuja un texto en pantalla en la posición (x, y)
    imagen = fuente.render(texto, True, color)  # convierte el string en imagen
    pantalla.blit(imagen, (x, y))               # pega la imagen en pantalla

def dibujar_texto_centrado(texto, fuente, color, y):
    #Dibuja un texto centrado horizontalmente a la altura y
    imagen = fuente.render(texto, True, color)   # convierte el string en imagen
    x = (ANCHO - imagen.get_width()) // 2        # calcula x para centrar
    pantalla.blit(imagen, (x, y))                # pega centrado

def dibujar_caja(x, y, ancho, alto, color_borde):
    #Dibuja un rectángulo con fondo oscuro y borde de color para resaltar secciones
    pygame.draw.rect(pantalla, GRIS_OSC, (x, y, ancho, alto))        # fondo oscuro
    pygame.draw.rect(pantalla, color_borde, (x, y, ancho, alto), 2)  # borde de color, grosor 2px

def calcular_puntaje(original, respuesta): #corregido no estaba funcionando bien (el resultado peor tenia mejor puntuación, se consultó a AI como arreglar y se hicieron los cambios)
    #Compara la frase objetivo con la respuesta de forma inteligente
    #Elimina espacios antes de comparar (MA QUETA == MAQUETA) #error que hacia que la puntuación fallara logicamente
    #Usa SequenceMatcher para encontrar partes en comun sin importar
    #la posicion exacta, asi una letra corrida no arruina todo lo que sigue
    #Devuelve un porcentaje de acierto del 0 al 100.
    original  = original.replace(" ", "").strip().upper()   # elimina espacios y pone en mayusculas
    respuesta = respuesta.replace(" ", "").strip().upper()  # lo mismo para la respuesta
    if not original:   # si la frase esta vacia el puntaje es 0
        return 0
    # SequenceMatcher.ratio() devuelve un valor entre 0.0 y 1.0
    # basado en los bloques de caracteres que coinciden en ambos textos
    similitud = SequenceMatcher(None, original, respuesta).ratio()
    return int(similitud * 100)  # convierte a porcentaje entero

def traducir_a_letras(morse_acumulado):
    #Convierte una cadena de código Morse en texto legible
    dict_inverso   = {v: k for k, v in diccionario_morse.items()}  # invierte el diccionario: código → letra
    palabras_morse = morse_acumulado.strip().split("   ")           # separa palabras por 3 espacios
    mensaje        = ""
    for palabra in palabras_morse:      # recorre cada palabra en Morse
        for l in palabra.split(" "):    # separa las letras dentro de la palabra
            if l in dict_inverso:       # si el código existe en el diccionario
                mensaje += dict_inverso[l]  # agrega la letra al mensaje
        mensaje += " "                  # espacio entre palabras
    return mensaje.strip()  #devuelve el mensaje sin espacios sobrantes

def color_puntaje(p):
    #Devuelve el color correspondiente según el puntaje recibido
    if p == 100:  return VERDE    # perfecto
    elif p >= 60: return AMARILLO # aceptable
    else:         return ROJO     # bajo


class CapturadorMorse: #en una clase se guardan funciones que entre todas hacen algo, ayuda a que se agrupen los datos que usan
    #Mide cuánto tiempo se mantiene presionada ESPACIO para decidir si es punto (.) o raya (-), y detecta silencios para separar letras y palabras
    
    def __init__(self):
        self.momento_presion = 0     # instante en que se presionó la tecla
        self.momento_soltar  = 0     # instante en que se soltó la tecla
        self.morse_final     = ""    # código Morse acumulado (letras ya confirmadas)
        self.letra_actual    = ""    # puntos/rayas de la letra que se escribe ahora
        self.presionado      = False # True si la tecla está presionada ahora mismo

    def presionar(self):
        #Se llama cuando el jugador presiona ESPACIO
        self.momento_presion = time.time() # registra el segundo de la presión
        self.presionado      = True # marca la tecla como activa

    def soltar(self):
        #Se llama cuando el jugador suelta ESPACIO; decide si fue punto o raya
        duracion            = time.time() - self.momento_presion  # duración de la presión
        self.presionado     = False                          # tecla inactiva
        self.momento_soltar = time.time()                    # registra cuándo se soltó

        if duracion < (unidad_tiempo * 2):  # presión corta = punto
            self.letra_actual += "."
        else:                               # presión larga = raya
            self.letra_actual += "-"

    def actualizar(self):
        #Se ejecuta en cada fotograma para detectar silencios.
        #Silencio 3 unidades = separa letras.
        #Silencio 7 unidades = separa palabras.
        if not self.presionado and self.momento_soltar > 0:  # solo si la tecla está suelta
            silencio = time.time() - self.momento_soltar      # segundos sin presionar

            if silencio > (unidad_tiempo * 3) and self.letra_actual:  # letra terminada
                self.morse_final += self.letra_actual + " "            # agrega letra con separador
                self.letra_actual = ""                                  # limpia el buffer

            if silencio > (unidad_tiempo * 7):                        # silencio de palabra
                if not self.morse_final.endswith("   "):               # evita duplicados
                    self.morse_final += "  "                           # agrega espacios de palabra

def turno_jugador(frase_objetivo, nombre_jugador, color_jugador):

    #Muestra la frase al jugador para que la escriba en Morse con ESPACIO.
    #nombre_jugador : 'JUGADOR A' o 'JUGADOR B'
    #color_jugador  : AMARILLO para A, AZUL para B
    #Retorna la traducción al presionar ENTER, o None si cierra la ventana.

    reloj      = pygame.time.Clock()  # controla los FPS del turno
    capturador = CapturadorMorse()    # capturador limpio para este turno

    while True:
        pantalla.fill(NEGRO)  # limpia la pantalla

        # Encabezado con el color del jugador actual
        dibujar_caja(0, 0, ANCHO, 70, color_jugador)                                            # caja de encabezado
        dibujar_texto_centrado(f"TURNO DEL {nombre_jugador}", fuente_titulo, color_jugador, 18) # nombre del jugador

        # Frase que debe escribir en Morse 
        dibujar_texto("Escribe esta frase en Morse:", fuente_pequena, GRIS, 50, 90)  # etiqueta
        dibujar_caja(40, 115, ANCHO - 80, 65, color_jugador)                         # caja de frase
        dibujar_texto_centrado(frase_objetivo, fuente_grande, BLANCO, 122)           # frase en grande

        # Código Morse capturado en tiempo real 
        dibujar_texto("Código Morse capturado:", fuente_pequena, GRIS, 50, 205)   # etiqueta
        dibujar_caja(40, 228, ANCHO - 80, 48, color_jugador)                       # caja de código
        morse_visible = capturador.morse_final + capturador.letra_actual            # código actual + letra en curso
        dibujar_texto(morse_visible[:60], fuente_mediana, color_jugador, 50, 237)  # muestra hasta 60 chars

        # Traducción en tiempo real 
        dibujar_texto("Interpretado:", fuente_pequena, GRIS, 50, 295)          # etiqueta
        traduccion = traducir_a_letras(capturador.morse_final)                 # traduce el morse acumulado
        dibujar_caja(40, 318, ANCHO - 80, 58, color_jugador)                   # caja de traducción
        dibujar_texto_centrado(traduccion, fuente_grande, color_jugador, 325)  # traducción en grande

        # Instrucciones de uso 
        dibujar_texto("Mantén ESPACIO = raya ( - )    Toca rápido = punto ( . )", fuente_pequena, BLANCO, 50, 398)

        # Botón de finalizar 
        dibujar_caja(40, 430, ANCHO - 80, 48, ROJO)                                         # caja roja
        dibujar_texto_centrado("Presiona ENTER cuando termines", fuente_pequena, ROJO, 443)  # instrucción

        pygame.display.flip()  # muestra todo lo dibujado en pantalla

        for evento in pygame.event.get():               # revisa todos los eventos
            if evento.type == pygame.QUIT:              # cierre de ventana → salir
                return None

            if evento.type == pygame.KEYDOWN:           # si presionó una tecla
                if evento.key == pygame.K_SPACE:        # ESPACIO → iniciar medición de Morse
                    capturador.presionar()

                if evento.key == pygame.K_RETURN:       # ENTER → finalizar turno
                    if capturador.letra_actual:          # si quedó una letra sin confirmar
                        capturador.morse_final += capturador.letra_actual  # la agrega al código
                        capturador.letra_actual = ""                        # limpia el buffer
                    return traducir_a_letras(capturador.morse_final)  # devuelve la traducción final

            if evento.type == pygame.KEYUP:             # si soltó una tecla
                if evento.key == pygame.K_SPACE:        # ESPACIO suelto → registrar punto o raya
                    capturador.soltar()

        capturador.actualizar()  # detecta silencios para separar letras y palabras
        reloj.tick(60)           # 60 FPS

def pantalla_transicion(nombre_siguiente, color_siguiente):
    #Avisa que es el turno del siguiente jugador y espera que presione ENTER.
    #Sirve para que el jugador anterior no vea el turno del siguiente.
    #Retorna True si presiona ENTER, False si cierra la ventana.
    reloj = pygame.time.Clock()  # controla los FPS de esta pantalla

    while True:
        pantalla.fill(NEGRO)  # limpia la pantalla

        # Mensaje de cambio de turno
        dibujar_texto_centrado(" -CAMBIO DE TURNO-", fuente_titulo, BLANCO, 180)          # título
        dibujar_texto_centrado("Ahora le toca a:", fuente_mediana, GRIS, 260)                   # etiqueta
        dibujar_texto_centrado(nombre_siguiente, fuente_grande, color_siguiente, 300)            # nombre del siguiente jugador
        dibujar_texto_centrado("Presiona ENTER cuando estés listo", fuente_pequena, BLANCO, 400) # instrucción

        pygame.display.flip()  # actualiza la pantalla

        for evento in pygame.event.get():           # revisa eventos
            if evento.type == pygame.QUIT:          # cierre de ventana
                return False
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_RETURN:   # ENTER → empezar el turno
                    return True

        reloj.tick(30)  # 30 FPS (pantalla estática)

def pantalla_resultados(frase_objetivo, traduccion_a, traduccion_b, puntaje_a, puntaje_b):
    #Muestra los resultados de ambos jugadores y anuncia al ganador de la ronda.
    #Retorna True para nueva partida, False para salir.
    reloj = pygame.time.Clock()  # controla los FPS de esta pantalla

    # Decide el texto y color del ganador según los puntajes
    if puntaje_a > puntaje_b:
        texto_ganador = "GANA EL JUGADOR A"
        col_ganador   = AMARILLO
    elif puntaje_b > puntaje_a:
        texto_ganador = "GANA EL JUGADOR B"
        col_ganador   = AZUL
    else:
        texto_ganador = "EMPATE"
        col_ganador   = BLANCO

    while True:
        pantalla.fill(NEGRO)  # limpia la pantalla

        # Título 
        dibujar_texto_centrado("─── RESULTADOS DE LA RONDA ───", fuente_titulo, BLANCO, 20)

        # Frase original 
        dibujar_texto("Frase original:", fuente_pequena, GRIS, 50, 72)     # etiqueta
        dibujar_caja(40, 92, ANCHO - 80, 52, BLANCO)                       # caja blanca
        dibujar_texto_centrado(frase_objetivo, fuente_grande, BLANCO, 97)  # frase en grande

        #Resultado Jugador A (izquierda)
        dibujar_caja(30, 162, 355, 130, AMARILLO)                                        # caja amarilla
        dibujar_texto("JUGADOR A", fuente_titulo, AMARILLO, 45, 168)                     # nombre
        dibujar_texto("Escribió:", fuente_pequena, GRIS, 45, 205)                        # etiqueta
        dibujar_texto(traduccion_a if traduccion_a else "(vacío)", fuente_mediana, BLANCO, 45, 228) # respuesta A
        dibujar_texto(f"Puntaje: {puntaje_a}%", fuente_mediana, color_puntaje(puntaje_a), 45, 260) # puntaje A

        # Resultado Jugador B (derecha)
        dibujar_caja(415, 162, 355, 130, AZUL)                                           # caja azul
        dibujar_texto("JUGADOR B", fuente_titulo, AZUL, 430, 168)                        # nombre
        dibujar_texto("Escribió:", fuente_pequena, GRIS, 430, 205)                       # etiqueta
        dibujar_texto(traduccion_b if traduccion_b else "(vacío)", fuente_mediana, BLANCO, 430, 228) # respuesta B
        dibujar_texto(f"Puntaje: {puntaje_b}%", fuente_mediana, color_puntaje(puntaje_b), 430, 260) # puntaje B

        # Ganador de la rond
        dibujar_caja(30, 308, ANCHO - 60, 58, col_ganador)                    # caja del ganador
        dibujar_texto_centrado(texto_ganador, fuente_titulo, col_ganador, 320) # texto del ganador

        #  Opciones
        dibujar_texto_centrado("ENTER → Nueva partida     ESC → Salir", fuente_pequena, GRIS, 420)

        pygame.display.flip()  # actualiza la pantalla

        for evento in pygame.event.get():             # revisa eventos
            if evento.type == pygame.QUIT:            # cierre de ventana
                return False
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_RETURN:     # ENTER → nueva partida
                    return True
                if evento.key == pygame.K_ESCAPE:     # ESC → salir
                    return False

        reloj.tick(30)  # 30 FPS

#juego

def jugar():
    #Coordina los turnos A y B en cada ronda y decide si continuar o salir
    jugando = True  # bandera del bucle principal

    while jugando:
        frase_objetivo = random.choice(frases)  # elige una frase al azar para ambos jugadores

        # ── Turno del Jugador A ──
        traduccion_a = turno_jugador(frase_objetivo, "JUGADOR A", AMARILLO)
        if traduccion_a is None:   # si cerró la ventana durante el turno A
            break

        # ── Transición: avisa al Jugador B que es su turno ──
        continuar = pantalla_transicion("JUGADOR B", AZUL)
        if not continuar:          # si cerró la ventana en la transición
            break

        # ── Turno del Jugador B (misma frase) ──
        traduccion_b = turno_jugador(frase_objetivo, "JUGADOR B", AZUL)
        if traduccion_b is None:   # si cerró la ventana durante el turno B
            break

        # ── Calcular puntajes ──
        puntaje_a = calcular_puntaje(frase_objetivo, traduccion_a)  # puntaje del Jugador A
        puntaje_b = calcular_puntaje(frase_objetivo, traduccion_b)  # puntaje del Jugador B

        # ── Mostrar resultados ──
        nueva_partida = pantalla_resultados(
            frase_objetivo, traduccion_a, traduccion_b, puntaje_a, puntaje_b
        )

        if not nueva_partida:   # si eligieron salir
            jugando = False

if __name__ == "__main__":  # solo corre si se ejecuta este archivo directamente
    jugar()        # inicia el juego
    pygame.quit()  # cierra pygame 