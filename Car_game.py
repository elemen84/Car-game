import pygame
import sys
import math
import random

# --- CONFIGURACIÓN Y CONSTANTES ---
ANCHO, ALTO = 1400, 1100
FPS = 60
COLOR_FONDO = (30, 30, 35)
COLOR_LINEAS = (200, 200, 200)
ROJO = (255, 50, 50)
AZUL = (50, 50, 255)
AMARILLO = (255, 215, 0)
BLANCO = (255, 255, 255)
VERDE = (50, 255, 50)


# --- CLASE PARTICULA DE CELEBRACIÓN ---
class Particula:
    def __init__(self, x, y, color):
        self.pos = pygame.math.Vector2(x, y)
        self.color = color
        self.vel = pygame.math.Vector2(
            random.uniform(-3, 3),
            random.uniform(-5, -2)
        )
        self.gravedad = 0.2
        self.tamano = random.randint(3, 8)
        self.vida = random.randint(40, 80)
        self.vida_maxima = self.vida

    def actualizar(self):
        self.vel.y += self.gravedad
        self.pos += self.vel
        self.vida -= 1
        return self.vida > 0

    def dibujar(self, pantalla):
        alpha = int(255 * (self.vida / self.vida_maxima))
        color_con_alpha = (*self.color, alpha)

        surf = pygame.Surface((self.tamano * 2, self.tamano * 2), pygame.SRCALPHA)
        pygame.draw.circle(surf, color_con_alpha, (self.tamano, self.tamano), self.tamano)
        pantalla.blit(surf, (int(self.pos.x - self.tamano), int(self.pos.y - self.tamano)))


# --- CLASE COCHE ---
class Coche:
    def __init__(self, x, y, imagen_path, teclas, angulo_inicial, es_ia=False, dificultad=None, escala=1.0):
        self.pos = pygame.math.Vector2(x, y)
        self.teclas = teclas
        self.es_ia = es_ia
        self.dificultad = dificultad

        self.ancho, self.alto = int(85 * escala), int(57 * escala)
        self.angulo = angulo_inicial
        self.velocidad_lineal = 0
        self.max_vel = 5
        self.aceleracion = 0.4
        self.friccion = 0.94
        self.vel_giro = 4

        self.radio_colision = max(self.ancho, self.alto) / 2 * 0.8
        self.rect_colision = pygame.Rect(0, 0, self.radio_colision * 2, self.radio_colision * 2)

        # Cargar imagen PNG
        try:
            img_temp = pygame.image.load(imagen_path).convert_alpha()
            img_temp = pygame.transform.rotate(img_temp, 90)  # Rotar 90 grados
            self.surf_base = pygame.transform.scale(img_temp, (self.ancho, self.alto))
        except:
            # Si no encuentra la imagen, crear rectángulo por defecto
            color = ROJO if "rojo" in imagen_path else AZUL
            self.surf_base = pygame.Surface((self.ancho, self.alto), pygame.SRCALPHA)
            pygame.draw.rect(self.surf_base, color, (0, 0, self.ancho, self.alto), border_radius=6)
            pygame.draw.rect(self.surf_base, (200, 230, 255), (self.ancho - 15, 5, 10, self.alto - 10), border_radius=2)

        # Variables IA
        self.tiempo_decision = 0
        self.accion_actual = None

        self.actualizar_rotacion()

    def actualizar_rotacion(self):
        self.surf_rotada = pygame.transform.rotate(self.surf_base, self.angulo)
        self.rect_rotado = self.surf_rotada.get_rect(center=self.pos)
        self.rect_colision.center = self.pos

    def controlar(self, keys):
        if keys[self.teclas[2]]:
            self.angulo += self.vel_giro
        if keys[self.teclas[3]]:
            self.angulo -= self.vel_giro

        if keys[self.teclas[0]]:
            self.velocidad_lineal = min(self.velocidad_lineal + self.aceleracion, self.max_vel)
        elif keys[self.teclas[1]]:
            self.velocidad_lineal = max(self.velocidad_lineal - self.aceleracion, -self.max_vel / 1.5)
        else:
            self.velocidad_lineal *= self.friccion

    def controlar_ia(self, bola_pos):
        """Control de la IA con diferentes niveles de dificultad"""
        self.tiempo_decision += 1

        # Parámetros según dificultad
        if self.dificultad == "easy":
            tiempo_reaccion = 30
            precision = 0.6
            velocidad_max = self.max_vel * 0.7
        elif self.dificultad == "normal":
            tiempo_reaccion = 15
            precision = 0.8
            velocidad_max = self.max_vel * 0.85
        else:  # difficult
            tiempo_reaccion = 5
            precision = 0.95
            velocidad_max = self.max_vel

        # Tomar decisión cada X frames
        if self.tiempo_decision >= tiempo_reaccion:
            self.tiempo_decision = 0

            # Calcular dirección hacia la bola
            dx = bola_pos.x - self.pos.x
            dy = bola_pos.y - self.pos.y
            angulo_objetivo = math.degrees(math.atan2(-dy, dx))

            # Añadir error según dificultad
            if random.random() > precision:
                angulo_objetivo += random.uniform(-30, 30)

            # Normalizar ángulos
            diff_angulo = (angulo_objetivo - self.angulo + 180) % 360 - 180

            # Decidir acción
            if abs(diff_angulo) > 10:
                if diff_angulo > 0:
                    self.accion_actual = "izquierda"
                else:
                    self.accion_actual = "derecha"
            else:
                distancia = math.sqrt(dx * dx + dy * dy)
                if distancia > 100:
                    self.accion_actual = "adelante"
                else:
                    self.accion_actual = "adelante"

        # Ejecutar acción
        if self.accion_actual == "izquierda":
            self.angulo += self.vel_giro
        elif self.accion_actual == "derecha":
            self.angulo -= self.vel_giro

        if self.accion_actual == "adelante":
            self.velocidad_lineal = min(self.velocidad_lineal + self.aceleracion, velocidad_max)
        else:
            self.velocidad_lineal *= self.friccion

    def actualizar(self, limites):
        pos_previa = self.pos.copy()
        rad = math.radians(self.angulo)
        self.pos.x += math.cos(rad) * self.velocidad_lineal
        self.pos.y -= math.sin(rad) * self.velocidad_lineal

        self.actualizar_rotacion()

        # Verificar colisión con límites
        if not limites.contains(self.rect_rotado):
            self.pos = pos_previa
            self.velocidad_lineal *= -0.6
            self.actualizar_rotacion()
            return

    def dibujar(self, pantalla):
        pantalla.blit(self.surf_rotada, self.rect_rotado)

        # Indicador IA
        if self.es_ia:
            pygame.draw.circle(pantalla, VERDE, (int(self.pos.x), int(self.pos.y - 30)), 8)
            pygame.draw.circle(pantalla, (0, 200, 0), (int(self.pos.x), int(self.pos.y - 30)), 8, 2)


# --- CLASE BOLA ---
class Bola:
    def __init__(self, x, y):
        self.pos = pygame.math.Vector2(x, y)
        self.radio = 18
        self.vel = pygame.math.Vector2(0, 0)
        self.friccion = 0.985  # Más inercia (antes 0.97)
        self.rect = pygame.Rect(x - self.radio, y - self.radio, self.radio * 2, self.radio * 2)

    def actualizar(self, limites):
        self.pos_previo = pygame.math.Vector2(self.pos)
        self.pos += self.vel
        self.vel *= self.friccion
        self.rect.center = self.pos

        if self.rect.left < limites.left:
            self.vel.x *= -0.8
            self.pos.x = limites.left + self.radio
        elif self.rect.right > limites.right:
            self.vel.x *= -0.8
            self.pos.x = limites.right - self.radio

        if self.rect.top < limites.top:
            self.vel.y *= -0.8
            self.pos.y = limites.top + self.radio
        elif self.rect.bottom > limites.bottom:
            self.vel.y *= -0.8
            self.pos.y = limites.bottom - self.radio

        if self.vel.length() < 0.1:
            self.vel = pygame.math.Vector2(0, 0)

    def dibujar(self, pantalla):
        pygame.draw.circle(pantalla, (10, 10, 10),
                           (int(self.pos.x + 3), int(self.pos.y + 3)), self.radio)
        pygame.draw.circle(pantalla, AMARILLO,
                           (int(self.pos.x), int(self.pos.y)), self.radio)
        pygame.draw.circle(pantalla, (255, 255, 200),
                           (int(self.pos.x - 6), int(self.pos.y - 6)), 6)


# --- CLASE PRINCIPAL DEL JUEGO ---
class Juego:
    def __init__(self):
        pygame.init()
        self.pantalla = pygame.display.set_mode((ANCHO, ALTO))
        pygame.display.set_caption("⚽ Car Soccer - First to 3 Wins ⚽")
        self.reloj = pygame.time.Clock()
        self.fuente_grande = pygame.font.SysFont("Verdana", 60, bold=True)
        self.fuente_mediana = pygame.font.SysFont("Verdana", 40, bold=True)
        self.fuente_chica = pygame.font.SysFont("Verdana", 25, bold=True)
        self.fuente_pequena = pygame.font.SysFont("Verdana", 20, bold=True)

        self.limites = pygame.Rect(60, 100, ANCHO - 120, ALTO - 180)
        self.meta_roja = pygame.Rect(60, ALTO // 2 - 100, 15, 200)
        self.meta_azul = pygame.Rect(ANCHO - 75, ALTO // 2 - 100, 15, 200)

        self.puntos_rojo = 0
        self.puntos_azul = 0
        self.juego_terminado = False
        self.ganador = None
        self.particulas = []
        self.tiempo_celebraccion = 0

        # Menú
        self.en_menu = True
        self.modo_juego = None  # "pvp" o "pvpc"
        self.dificultad = None  # "easy", "normal", "difficult"

    def mostrar_menu(self):
        """Menú principal de selección"""
        self.pantalla.fill(COLOR_FONDO)

        # Título
        txt_titulo = self.fuente_grande.render("CAR SOCCER", True, AMARILLO)
        self.pantalla.blit(txt_titulo, (ANCHO // 2 - txt_titulo.get_width() // 2, 100))

        # Opciones
        txt_pvp = self.fuente_mediana.render("1 - Player vs Player", True, BLANCO)
        txt_pvpc = self.fuente_mediana.render("2 - Player vs PC", True, BLANCO)

        self.pantalla.blit(txt_pvp, (ANCHO // 2 - txt_pvp.get_width() // 2, 300))
        self.pantalla.blit(txt_pvpc, (ANCHO // 2 - txt_pvpc.get_width() // 2, 400))

        txt_info = self.fuente_chica.render("Presiona 1 o 2 para seleccionar", True, COLOR_LINEAS)
        self.pantalla.blit(txt_info, (ANCHO // 2 - txt_info.get_width() // 2, 600))

        pygame.display.flip()

    def mostrar_menu_dificultad(self):
        """Menú de selección de dificultad"""
        self.pantalla.fill(COLOR_FONDO)

        txt_titulo = self.fuente_grande.render("SELECCIONA DIFICULTAD", True, AMARILLO)
        self.pantalla.blit(txt_titulo, (ANCHO // 2 - txt_titulo.get_width() // 2, 100))

        txt_easy = self.fuente_mediana.render("1 - Easy", True, VERDE)
        txt_normal = self.fuente_mediana.render("2 - Normal", True, AMARILLO)
        txt_hard = self.fuente_mediana.render("3 - Difficult", True, ROJO)

        self.pantalla.blit(txt_easy, (ANCHO // 2 - txt_easy.get_width() // 2, 300))
        self.pantalla.blit(txt_normal, (ANCHO // 2 - txt_normal.get_width() // 2, 400))
        self.pantalla.blit(txt_hard, (ANCHO // 2 - txt_hard.get_width() // 2, 500))

        pygame.display.flip()

    def resetear_posiciones(self):
        teclas_rojo = [pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT]  # Izquierdo = Flechas
        teclas_azul = [pygame.K_w, pygame.K_s, pygame.K_a, pygame.K_d]  # Derecho = WASD

        self.coche_rojo = Coche(ANCHO // 4 - 60, ALTO // 2, "coche_rojo.png", teclas_rojo, 0, escala=1.0)

        if self.modo_juego == "pvpc":
            self.coche_azul = Coche(3 * ANCHO // 4 + 60, ALTO // 2, "coche_azul.png",
                                    teclas_azul, 180, es_ia=True, dificultad=self.dificultad, escala=1.20)
        else:
            self.coche_azul = Coche(3 * ANCHO // 4 + 60, ALTO // 2, "coche_azul.png", teclas_azul, 180, escala=1.20)

        self.bola = Bola(ANCHO // 2, ALTO // 2)

    def verificar_colision_circulo_circulo(self, pos1, radio1, pos2, radio2):
        dx = pos1.x - pos2.x
        dy = pos1.y - pos2.y
        distancia = math.sqrt(dx * dx + dy * dy)
        return distancia < (radio1 + radio2)

    def resolver_colision_bola_coche(self, coche, bola):
        dx = bola.pos.x - coche.pos.x
        dy = bola.pos.y - coche.pos.y
        distancia = math.sqrt(dx * dx + dy * dy)

        if distancia == 0:
            dx, dy = 1, 0
            distancia = 1

        dx /= distancia
        dy /= distancia

        distancia_minima = coche.radio_colision + bola.radio
        superposicion = distancia_minima - distancia

        if superposicion > 0:
            # Separar COMPLETAMENTE la bola del coche
            # Mover la bola fuera del radio de colisión con margen extra
            separacion_total = superposicion + 5
            bola.pos.x += dx * separacion_total
            bola.pos.y += dy * separacion_total
            bola.rect.center = bola.pos

            rad = math.radians(coche.angulo)
            vel_coche_x = math.cos(rad) * coche.velocidad_lineal
            vel_coche_y = -math.sin(rad) * coche.velocidad_lineal

            # Calcular la velocidad relativa
            producto_punto = dx * vel_coche_x + dy * vel_coche_y

            if producto_punto > 0:
                # El coche se mueve hacia la bola
                fuerza = max(abs(coche.velocidad_lineal), 3.0) * 1.8
                bola.vel.x = dx * fuerza + vel_coche_x * 0.5
                bola.vel.y = dy * fuerza + vel_coche_y * 0.5
            else:
                # Colisión lateral o trasera
                fuerza = 2.5
                bola.vel.x = dx * fuerza
                bola.vel.y = dy * fuerza

            return True

        return False

    def detectar_colision_continua(self, coche, bola):
        if bola.vel.length() < 5:
            return self.verificar_colision_circulo_circulo(
                bola.pos, bola.radio,
                coche.pos, coche.radio_colision
            )

        start = bola.pos_previo
        end = bola.pos
        circle_center = coche.pos
        circle_radius = coche.radio_colision + bola.radio

        d = end - start
        f = start - circle_center

        a = d.dot(d)
        b = 2 * f.dot(d)
        c = f.dot(f) - circle_radius * circle_radius

        discriminant = b * b - 4 * a * c

        if discriminant >= 0:
            discriminant = math.sqrt(discriminant)
            t1 = (-b - discriminant) / (2 * a)
            t2 = (-b + discriminant) / (2 * a)

            if 0 <= t1 <= 1 or 0 <= t2 <= 1:
                return True

        return False

    def crear_particulas_celebracion(self, x, y, cantidad=50):
        colores_celebracion = [
            (255, 255, 0), (255, 105, 180), (0, 255, 255),
            (255, 165, 0), (255, 0, 255), (0, 255, 0), (255, 255, 255)
        ]

        for _ in range(cantidad):
            color = random.choice(colores_celebracion)
            self.particulas.append(Particula(x, y, color))

    def procesar_colisiones(self):
        """Aplicar física de impacto cuando hay contacto"""
        coches = [self.coche_rojo, self.coche_azul]
        impactos = []  # Guardar impactos para combinarlos

        for coche in coches:
            dx = self.bola.pos.x - coche.pos.x
            dy = self.bola.pos.y - coche.pos.y
            distancia = math.sqrt(dx * dx + dy * dy)

            distancia_minima = coche.radio_colision + self.bola.radio

            # Solo aplicar física si hay contacto
            if distancia < distancia_minima:
                if distancia < 0.1:
                    dx, dy = random.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
                    distancia = 1
                else:
                    dx /= distancia
                    dy /= distancia

                # Calcular velocidad del coche
                rad = math.radians(coche.angulo)
                vel_x = math.cos(rad) * coche.velocidad_lineal
                vel_y = -math.sin(rad) * coche.velocidad_lineal
                velocidad_coche = math.sqrt(vel_x * vel_x + vel_y * vel_y)

                producto_punto = dx * vel_x + dy * vel_y

                # Calcular fuerza del impacto
                if velocidad_coche > 0.5:  # Coche en movimiento
                    if producto_punto > 0:
                        # Golpe frontal
                        multiplicador = 1.8
                        fuerza_x = dx * velocidad_coche * multiplicador + vel_x * 0.6
                        fuerza_y = dy * velocidad_coche * multiplicador + vel_y * 0.6
                    else:
                        # Golpe lateral/trasero
                        fuerza_x = dx * velocidad_coche * 0.8
                        fuerza_y = dy * velocidad_coche * 0.8
                else:
                    # Coche quieto: REBOTE - la bola rebota contra el coche estático
                    # Reflejar velocidad de la bola
                    vel_bola_x = self.bola.vel.x
                    vel_bola_y = self.bola.vel.y

                    # Calcular componente normal de la velocidad
                    vel_normal = vel_bola_x * dx + vel_bola_y * dy

                    # Rebote con pérdida de energía (0.7 = coeficiente de restitución)
                    fuerza_x = vel_bola_x - 1.7 * vel_normal * dx
                    fuerza_y = vel_bola_y - 1.7 * vel_normal * dy

                impactos.append({
                    'fuerza_x': fuerza_x,
                    'fuerza_y': fuerza_y,
                    'dx': dx,
                    'dy': dy,
                    'distancia': distancia,
                    'distancia_minima': distancia_minima,
                    'velocidad_coche': velocidad_coche
                })

        # Si hay impactos, aplicarlos
        if len(impactos) == 1:
            # Un solo coche golpea - separar COMPLETAMENTE la bola
            superposicion = impactos[0]['distancia_minima'] - impactos[0]['distancia']
            separacion_total = superposicion + 3  # Margen extra
            self.bola.pos.x += impactos[0]['dx'] * separacion_total
            self.bola.pos.y += impactos[0]['dy'] * separacion_total
            self.bola.rect.center = self.bola.pos

            self.bola.vel.x = impactos[0]['fuerza_x']
            self.bola.vel.y = impactos[0]['fuerza_y']

        elif len(impactos) == 2:
            # Dos coches golpean
            # Si ambos están quietos, es un rebote doble
            if impactos[0]['velocidad_coche'] < 0.5 and impactos[1]['velocidad_coche'] < 0.5:
                # Rebote entre dos coches estáticos - usar solo el primero
                superposicion = impactos[0]['distancia_minima'] - impactos[0]['distancia']
                separacion_total = superposicion + 3
                self.bola.pos.x += impactos[0]['dx'] * separacion_total
                self.bola.pos.y += impactos[0]['dy'] * separacion_total
                self.bola.rect.center = self.bola.pos

                self.bola.vel.x = impactos[0]['fuerza_x']
                self.bola.vel.y = impactos[0]['fuerza_y']
            else:
                # Al menos uno se mueve: sumar fuerzas
                fuerza_total_x = impactos[0]['fuerza_x'] + impactos[1]['fuerza_x']
                fuerza_total_y = impactos[0]['fuerza_y'] + impactos[1]['fuerza_y']

                # Separar bola hacia donde haya menos presión
                dx_total = impactos[0]['dx'] + impactos[1]['dx']
                dy_total = impactos[0]['dy'] + impactos[1]['dy']
                magnitud = math.sqrt(dx_total ** 2 + dy_total ** 2)

                if magnitud > 0.1:
                    dx_total /= magnitud
                    dy_total /= magnitud
                    self.bola.pos.x += dx_total * 5
                    self.bola.pos.y += dy_total * 5
                else:
                    # Si está exactamente en medio, empujar hacia arriba
                    self.bola.pos.y -= 5

                self.bola.rect.center = self.bola.pos

                # Aplicar fuerza combinada
                self.bola.vel.x = fuerza_total_x
                self.bola.vel.y = fuerza_total_y

    def verificar_y_corregir_superposicion_bola_coches(self):
        """Evitar que la bola se superponga con los coches"""
        coches = [self.coche_rojo, self.coche_azul]

        for coche in coches:
            dx = self.bola.pos.x - coche.pos.x
            dy = self.bola.pos.y - coche.pos.y
            distancia = math.sqrt(dx * dx + dy * dy)
            distancia_minima = coche.radio_colision + self.bola.radio

            if distancia < distancia_minima:
                # Empujar la bola fuera del coche
                if distancia < 0.1:
                    dx, dy = 1, 0
                    distancia = 1

                factor = distancia_minima / distancia
                self.bola.pos.x = coche.pos.x + dx * factor
                self.bola.pos.y = coche.pos.y + dy * factor
                self.bola.rect.center = self.bola.pos

    def verificar_victoria(self):
        if self.puntos_rojo >= 3:
            self.ganador = "ROJO"
            self.juego_terminado = True
            for _ in range(3):
                self.crear_particulas_celebracion(
                    random.randint(100, ANCHO - 100),
                    random.randint(150, ALTO - 150), 30
                )
            self.tiempo_celebraccion = 180

        elif self.puntos_azul >= 3:
            self.ganador = "AZUL"
            self.juego_terminado = True
            for _ in range(3):
                self.crear_particulas_celebracion(
                    random.randint(100, ANCHO - 100),
                    random.randint(150, ALTO - 150), 30
                )
            self.tiempo_celebraccion = 180

    def actualizar(self):
        if self.juego_terminado:
            if self.tiempo_celebraccion > 0:
                self.tiempo_celebraccion -= 1
                self.particulas = [p for p in self.particulas if p.actualizar()]

                if random.random() < 0.3 and self.tiempo_celebraccion > 60:
                    self.crear_particulas_celebracion(
                        random.randint(100, ANCHO - 100),
                        random.randint(150, ALTO - 150), 10
                    )
            else:
                self.juego_terminado = False
                self.puntos_rojo = 0
                self.puntos_azul = 0
                self.ganador = None
                self.particulas = []
                self.en_menu = True
                self.modo_juego = None
                self.dificultad = None
            return

        keys = pygame.key.get_pressed()
        self.coche_rojo.controlar(keys)

        if self.coche_azul.es_ia:
            self.coche_azul.controlar_ia(self.bola.pos)
        else:
            self.coche_azul.controlar(keys)

        # Actualizar coches
        self.coche_rojo.actualizar(self.limites)
        self.coche_azul.actualizar(self.limites)

        # Colisión entre coches (sólidos)
        dx = self.coche_azul.pos.x - self.coche_rojo.pos.x
        dy = self.coche_azul.pos.y - self.coche_rojo.pos.y
        distancia = math.sqrt(dx * dx + dy * dy)
        distancia_minima = self.coche_rojo.radio_colision + self.coche_azul.radio_colision

        if distancia < distancia_minima:
            # Normalizar vector
            if distancia < 0.1:
                dx, dy = 1, 0
                distancia = 1

            nx = dx / distancia
            ny = dy / distancia

            # Separar coches completamente
            superposicion = distancia_minima - distancia
            self.coche_rojo.pos.x -= nx * (superposicion / 2 + 2)
            self.coche_rojo.pos.y -= ny * (superposicion / 2 + 2)
            self.coche_azul.pos.x += nx * (superposicion / 2 + 2)
            self.coche_azul.pos.y += ny * (superposicion / 2 + 2)

            self.coche_rojo.actualizar_rotacion()
            self.coche_azul.actualizar_rotacion()

            # Transferencia de momentum (rebote)
            vel_relativa_x = self.coche_rojo.velocidad_lineal * math.cos(math.radians(self.coche_rojo.angulo)) - \
                             self.coche_azul.velocidad_lineal * math.cos(math.radians(self.coche_azul.angulo))
            vel_relativa_y = -self.coche_rojo.velocidad_lineal * math.sin(math.radians(self.coche_rojo.angulo)) + \
                             self.coche_azul.velocidad_lineal * math.sin(math.radians(self.coche_azul.angulo))

            # Producto punto para determinar si se están acercando
            vel_rel_normal = vel_relativa_x * nx + vel_relativa_y * ny

            if vel_rel_normal < 0:  # Se están acercando
                # Aplicar rebote
                impulso = vel_rel_normal * 0.8

                rad_rojo = math.radians(self.coche_rojo.angulo)
                componente_rojo = (math.cos(rad_rojo) * nx - math.sin(rad_rojo) * ny)
                self.coche_rojo.velocidad_lineal -= impulso * componente_rojo * 0.5

                rad_azul = math.radians(self.coche_azul.angulo)
                componente_azul = (math.cos(rad_azul) * nx - math.sin(rad_azul) * ny)
                self.coche_azul.velocidad_lineal += impulso * componente_azul * 0.5

        # Actualizar bola
        self.bola.actualizar(self.limites)

        # Aplicar física de impacto
        self.procesar_colisiones()

        # Verificar que la bola nunca se superponga con los coches
        self.verificar_y_corregir_superposicion_bola_coches()

        if self.bola.rect.colliderect(self.meta_roja):
            self.puntos_azul += 1
            self.verificar_victoria()
            if not self.juego_terminado:
                self.mostrar_mensaje_gol("¡GOL DE AZUL!")
                self.resetear_posiciones()

        elif self.bola.rect.colliderect(self.meta_azul):
            self.puntos_rojo += 1
            self.verificar_victoria()
            if not self.juego_terminado:
                self.mostrar_mensaje_gol("¡GOL DE ROJO!")
                self.resetear_posiciones()

    def mostrar_mensaje_gol(self, mensaje):
        self.dibujar()
        txt = self.fuente_grande.render(mensaje, True, BLANCO)
        rect_txt = txt.get_rect(center=(ANCHO // 2, ALTO // 2))

        overlay = pygame.Surface((ANCHO, 100), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.pantalla.blit(overlay, (0, ALTO // 2 - 50))

        self.pantalla.blit(txt, rect_txt)
        pygame.display.flip()
        pygame.time.wait(800)

    def dibujar(self):
        self.pantalla.fill(COLOR_FONDO)

        pygame.draw.rect(self.pantalla, (40, 50, 40), self.limites)
        pygame.draw.rect(self.pantalla, COLOR_LINEAS, self.limites, 3)
        pygame.draw.line(self.pantalla, COLOR_LINEAS, (ANCHO // 2, 100), (ANCHO // 2, ALTO - 80), 2)
        pygame.draw.circle(self.pantalla, COLOR_LINEAS, (ANCHO // 2, ALTO // 2), 100, 2)

        pygame.draw.rect(self.pantalla, ROJO, self.meta_roja)
        pygame.draw.rect(self.pantalla, AZUL, self.meta_azul)

        self.bola.dibujar(self.pantalla)
        self.coche_rojo.dibujar(self.pantalla)
        self.coche_azul.dibujar(self.pantalla)

        for particula in self.particulas:
            particula.dibujar(self.pantalla)

        txt_score = self.fuente_grande.render(f"{self.puntos_rojo}   -   {self.puntos_azul}", True, BLANCO)
        score_x = ANCHO // 2 - txt_score.get_width() // 2
        score_y = 20
        self.pantalla.blit(txt_score, (score_x, score_y))

        txt_best_of = self.fuente_pequena.render("Best of 5", True, BLANCO)
        best_of_x = ANCHO - txt_best_of.get_width() - 20
        best_of_y = 25
        self.pantalla.blit(txt_best_of, (best_of_x, best_of_y))

        # Indicador de modo
        modo_txt = "Player vs Player" if self.modo_juego == "pvp" else f"Player vs PC ({self.dificultad.upper()})"
        txt_modo = self.fuente_pequena.render(modo_txt, True, BLANCO)
        self.pantalla.blit(txt_modo, (20, 25))

        pygame.draw.line(self.pantalla, COLOR_LINEAS,
                         (score_x, score_y + txt_score.get_height() + 5),
                         (score_x + txt_score.get_width(), score_y + txt_score.get_height() + 5), 2)

        if self.juego_terminado and self.ganador:
            overlay = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            self.pantalla.blit(overlay, (0, 0))

            color_ganador = ROJO if self.ganador == "ROJO" else AZUL
            txt_ganador = self.fuente_grande.render(f"¡GANADOR JUGADOR {self.ganador}!!", True, color_ganador)
            rect_ganador = txt_ganador.get_rect(center=(ANCHO // 2, ALTO // 2 - 50))
            self.pantalla.blit(txt_ganador, rect_ganador)

            txt_continuar = self.fuente_mediana.render("Volviendo al menú en 3 segundos...", True, BLANCO)
            rect_continuar = txt_continuar.get_rect(center=(ANCHO // 2, ALTO // 2 + 50))
            self.pantalla.blit(txt_continuar, rect_continuar)

            if self.tiempo_celebraccion > 120:
                txt_felicidades = self.fuente_mediana.render("¡FELICIDADES!", True, AMARILLO)
                rect_felicidades = txt_felicidades.get_rect(center=(ANCHO // 2, ALTO // 2 + 120))
                self.pantalla.blit(txt_felicidades, rect_felicidades)

        pygame.display.flip()

    def ejecutar(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if self.en_menu and self.modo_juego is None:
                        if event.key == pygame.K_1:
                            self.modo_juego = "pvp"
                            self.en_menu = False
                            self.resetear_posiciones()
                        elif event.key == pygame.K_2:
                            self.modo_juego = "pvpc"

                    elif self.en_menu and self.modo_juego == "pvpc" and self.dificultad is None:
                        if event.key == pygame.K_1:
                            self.dificultad = "easy"
                            self.en_menu = False
                            self.resetear_posiciones()
                        elif event.key == pygame.K_2:
                            self.dificultad = "normal"
                            self.en_menu = False
                            self.resetear_posiciones()
                        elif event.key == pygame.K_3:
                            self.dificultad = "difficult"
                            self.en_menu = False
                            self.resetear_posiciones()

                    if event.key == pygame.K_ESCAPE:
                        self.en_menu = True
                        self.modo_juego = None
                        self.dificultad = None
                        self.puntos_rojo = 0
                        self.puntos_azul = 0

            if self.en_menu:
                if self.modo_juego is None:
                    self.mostrar_menu()
                elif self.modo_juego == "pvpc" and self.dificultad is None:
                    self.mostrar_menu_dificultad()
            else:
                self.actualizar()
                self.dibujar()

            self.reloj.tick(FPS)


if __name__ == "__main__":
    Juego().ejecutar()