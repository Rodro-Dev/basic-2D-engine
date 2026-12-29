import math
import os
import random
import pygame as pyg

RED = (255,0,0)
Vector2D = lambda x,y: pyg.Vector2((x,y))

class GameSettings:
    def __init__(self, screen_width: int, screen_height: int, FPS_obj: float, BG_Color: pyg.Color = (0,0,0)):
        self.BG_Color = BG_Color
        self.screen_height = screen_height
        self.screen_width = screen_width
        self.FPS_objetive = FPS_obj
        self.clock = pyg.time.Clock()
    def FPS_tick(self):
        return self.clock.tick(self.FPS_objetive)
    def display_flip(self):
        pyg.display.flip()
    
class Shape:
    def __init__(self, shape:str, pos: pyg.Vector2, size: tuple):
        self.shape = shape
        self.size = size
        self.pos = pos
    
    def generate(self,surface,coloros:pyg.Color):
        match self.shape:
            case "Rect":
                form = pyg.Rect(self.pos,self.size)
                pyg.draw.rect(surface,coloros,form)
            case "Circle":
                pyg.draw.circle(surface,coloros,self.pos, self.size[0])
        return None

class Assets:
    """Carga cada archivo una sola vez."""
    images, sounds, fonts = {}, {}, {}

    @classmethod
    def image(cls, path: str, size: tuple = None):
        key = (path, size)
        if key not in cls.images:
            img = pyg.image.load(path).convert_alpha()
            cls.images[key] = pyg.transform.scale(img, size) if size else img
        return cls.images[key]

    @classmethod
    def play(cls, path: str, volume: float = 1.0):
        # Sin audio o sin archivo, el juego sigue funcionando
        if not pyg.mixer.get_init() or not os.path.exists(path):
            return
        if path not in cls.sounds:
            cls.sounds[path] = pyg.mixer.Sound(path)
        cls.sounds[path].set_volume(volume)
        cls.sounds[path].play()

    @classmethod
    def text(cls, screen, text: str, pos, size: int = 24, color=(255,255,255)):
        if size not in cls.fonts:
            cls.fonts[size] = pyg.font.Font(None, size)
        screen.blit(cls.fonts[size].render(text, True, color), pos)

class Timers:
    def __init__(self):
        self.items = []

    def after(self, seconds: float, func, repeat: bool = False):
        self.items.append([seconds, seconds, func, repeat])

    def update(self, dt: float):
        for item in list(self.items):
            item[0] -= dt
            if item[0] <= 0:
                item[2]()
                if item[3]:
                    item[0] += item[1]
                else:
                    self.items.remove(item)

class Camera:
    # Modos: "fixed" (clavada), "deadzone" (margen central), "smooth" (se arrastra)
    def __init__(self, width: int, height: int, mode: str = "fixed",
                 deadzone: tuple = (200, 120), smoothness: float = 4.0):
        self.width = width
        self.height = height
        self.mode = mode
        self.deadzone = deadzone
        self.smoothness = smoothness  # más alto = alcanza antes al jugador
        self.offset = pyg.Vector2(0, 0)
        self.bounds = None  # pyg.Rect con los límites del mundo
        self.shake_time = 0.0
        self.shake_power = 0.0
        self.jitter = pyg.Vector2(0, 0)

    def shake(self, power: float = 8, seconds: float = 0.25):
        self.shake_power, self.shake_time = power, seconds

    @property
    def view(self):
        return self.offset + self.jitter

    def screen_to_world(self, pos):
        return pyg.Vector2(pos) + self.view

    def follow(self, target: "Entity", dt: float = 0):
        center = pyg.Vector2(target.get_rect().center)
        goal = center - (self.width / 2, self.height / 2)
        match self.mode:
            case "fixed":
                self.offset.update(goal)
            case "deadzone":
                # Solo se mueve cuando el jugador sale del margen
                for axis in (0, 1):
                    half = self.deadzone[axis] / 2
                    diff = goal[axis] - self.offset[axis]
                    if diff > half:
                        self.offset[axis] += diff - half
                    elif diff < -half:
                        self.offset[axis] += diff + half
            case "smooth":
                t = 1 - math.exp(-self.smoothness * dt)
                self.offset += (goal - self.offset) * t
        if self.bounds:
            b = self.bounds
            self.offset.x = max(b.left, min(self.offset.x, b.right - self.width))
            self.offset.y = max(b.top, min(self.offset.y, b.bottom - self.height))
        self.shake_time = max(0.0, self.shake_time - dt)
        p = self.shake_power if self.shake_time else 0
        self.jitter.update(random.uniform(-p, p), random.uniform(-p, p))

class Particle:
    def __init__(self, pos, velocity, gravity, lifetime, size, color, shape, image):
        self.pos = pyg.Vector2(pos)
        self.velocity = velocity
        self.gravity = gravity
        self.lifetime = lifetime
        self.size = size
        self.color = color
        self.shape = shape
        self.image = image

    def update(self, dt: float):
        self.velocity += self.gravity * dt
        self.pos += self.velocity * dt
        self.lifetime -= dt

    def render(self, screen: pyg.Surface, offset):
        pos = self.pos - offset
        if self.image:
            screen.blit(self.image, self.image.get_rect(center=pos))
        elif self.shape == "Circle":
            pyg.draw.circle(screen, self.color, pos, self.size / 2)
        else:
            rect = pyg.FRect(0, 0, self.size, self.size)
            rect.center = pos
            pyg.draw.rect(screen, self.color, rect)

class ParticleSystem:
    def __init__(self, color: tuple = (255,255,255), size: float = 6,
                 direction: tuple = (0, -1), spread: float = 30, speed: float = 100,
                 gravity: tuple = (0, 0), lifetime: float = 0.5,
                 shape: str = "Rect", image: str = None, max_particles: int = 500):
        self.color = color
        self.size = size
        self.direction = pyg.Vector2(direction)
        self.spread = spread  # grados de apertura aleatoria
        self.speed = speed
        self.gravity = pyg.Vector2(gravity)
        self.lifetime = lifetime
        self.shape = shape  # "Rect" o "Circle"
        self.image = pyg.image.load(image).convert_alpha() if image else None
        self.particles = []
        self.pending = 0.0
        self.max_particles = max_particles

    def emit(self, pos, count: int = 1):
        image = None
        if self.image and count > 0:
            image = pyg.transform.scale(self.image, (self.size, self.size))
        for _ in range(min(count, self.max_particles - len(self.particles))):
            velocity = pyg.Vector2(0, 0)
            if self.direction:
                angle = random.uniform(-self.spread / 2, self.spread / 2)
                velocity = self.direction.normalize().rotate(angle) * self.speed
            self.particles.append(Particle(pos, velocity, self.gravity, self.lifetime,
                                           self.size, self.color, self.shape, image))

    def emit_rate(self, pos, rate: float, dt: float):
        # rate = partículas por segundo, independiente de los FPS
        self.pending += rate * dt
        count = int(self.pending)
        self.pending -= count
        self.emit(pos, count)

    def update(self, dt: float):
        for p in self.particles:
            p.update(dt)
        self.particles = [p for p in self.particles if p.lifetime > 0]

    def render(self, screen: pyg.Surface, camera: Camera = None):
        offset = camera.view if camera else (0, 0)
        for p in self.particles:
            p.render(screen, offset)

class Entity:
    def __init__(self, name: str, pos: tuple, shape: str, sizeXY: tuple,
                 velocity: pyg.Vector2 = (0, 0), speed: float = 0, image: str = None,
                 color: tuple = RED, solid: bool = False, animations: dict = None,
                 frame_time: float = 0.15, layer: int = 0, tags: tuple = (),
                 gravity: float = 0):
        self.name = name
        self.pos = pyg.Vector2(pos)
        self.shape = shape
        self.size = sizeXY
        self.velocity = pyg.Vector2(velocity)
        self.speed = speed
        self.color = color
        self.solid = solid
        self.layer = layer          # mayor = se dibuja encima
        self.tags = set(tags)
        self.gravity = gravity      # px/s², 0 = sin gravedad
        self.fall = 0.0
        self.on_ground = False
        self.flip_x = False
        self.visible = True
        self.alive = True
        self.on_collide = None      # función(yo, otro)
        self.image = self.load_image(image) if image else None
        # {"idle": [archivos], "walk": [archivos]}
        self.animations = {key: [self.load_image(f) for f in files]
                           for key, files in (animations or {}).items()}
        self.frame_time = frame_time
        self.state = "idle"
        self.frame = 0
        self.timer = 0.0
        if "idle" in self.animations:
            self.image = self.animations["idle"][0]

    def load_image(self, path: str):
        return Assets.image(path, tuple(self.size))

    def kill(self):
        self.alive = False

    def jump(self, force: float):
        if self.on_ground:
            self.fall = -force
            self.on_ground = False

    def animate(self, dt: float):
        state = "walk" if self.velocity else "idle"
        if state != self.state:
            self.state, self.frame, self.timer = state, 0, 0.0
        frames = self.animations.get(state)
        if not frames:
            return
        self.timer += dt
        if self.timer >= self.frame_time:
            self.timer -= self.frame_time
            self.frame += 1
        self.image = frames[self.frame % len(frames)]

    def get_rect(self):
        if self.shape == "Circle" and not self.image:
            r = self.size[0]
            return pyg.FRect(self.pos.x - r, self.pos.y - r, r * 2, r * 2)
        return pyg.FRect(self.pos, self.size)

    def collides_with(self, other: "Entity"):
        return self.get_rect().colliderect(other.get_rect())

    def update(self, dt: float, solids: list = ()):
        move = self.velocity * self.speed * dt
        if self.gravity:
            self.fall += self.gravity * dt
            move.y += self.fall * dt
            self.on_ground = False
        if self.velocity.x:
            self.flip_x = self.velocity.x < 0
        # Un eje a la vez: permite deslizarse por las paredes
        for axis in (0, 1):
            if not move[axis]:
                continue
            self.pos[axis] += move[axis]
            for other in solids:
                if other is self or not self.collides_with(other):
                    continue
                mine, wall = self.get_rect(), other.get_rect()
                if move[axis] > 0:
                    self.pos[axis] += wall.topleft[axis] - mine.bottomright[axis]
                else:
                    self.pos[axis] += wall.bottomright[axis] - mine.topleft[axis]
                if axis == 1 and self.gravity:
                    self.on_ground = move.y > 0
                    self.fall = 0.0
        self.animate(dt)

    def render(self, screen: pyg.Surface, offset: pyg.Vector2 = (0, 0)):
        if not self.visible:
            return
        pos = self.pos - offset
        if self.image:
            screen.blit(pyg.transform.flip(self.image, self.flip_x, False), pos)
        else:
            Shape(self.shape, pos, self.size).generate(screen, pyg.Color(self.color))

class InputManager:
    def __init__(self):
        self.binds: dict = {}
        self.update()

    def bind(self, action: str, *keys: str):
        self.binds[action] = keys

    def unbind(self, action: str):
        self.binds.pop(action, None)

    def get_binds(self):
        return self.binds

    def update(self):
        self.keypress = pyg.key.get_pressed()
        self.keyjustp = pyg.key.get_just_pressed()
        self.keyjustr = pyg.key.get_just_released()
        self.mouse_pos = pyg.mouse.get_pos()
        self.mouse_click = pyg.mouse.get_just_pressed()

    def _check(self, state, name: str):
        return any(state[pyg.key.key_code(k)] for k in self.binds.get(name, (name,)))

    def is_pressed(self, name: str):
        return self._check(self.keypress, name)

    def is_just_pressed(self, name: str):
        return self._check(self.keyjustp, name)

    def is_just_released(self, name: str):
        return self._check(self.keyjustr, name)

    def axis(self, negative: str, positive: str):
        return self.is_pressed(positive) - self.is_pressed(negative)

class Scene:
    def __init__(self):
        self.entities = {}
        self.systems = []  # sistemas de partículas
        self.timers = Timers()
        self._next_id = 0

    def add_entity(self, ent: Entity):
        while ent.name in self.entities:
            self._next_id += 1
            ent.name = f"{ent.name}_{self._next_id}"
        self.entities[ent.name] = ent
        return ent

    def remove_entity(self, name: str):
        if name in self.entities:
            self.entities[name].kill()

    def get(self, name: str):
        return self.entities.get(name)

    def find(self, tag: str):
        return [e for e in self.entities.values() if tag in e.tags and e.alive]

    def add_particles(self, system: ParticleSystem):
        self.systems.append(system)
        return system

    def add_tilemap(self, rows: list, tile: int = 40, color=(90, 90, 110)):
        for y, row in enumerate(rows):
            for x, char in enumerate(row):
                if char == "#":
                    self.add_entity(Entity("Tile", (x * tile, y * tile), "Rect", (tile, tile),
                                           color=color, solid=True, tags=("tile",)))

    def update(self, dt):
        self.timers.update(dt)
        solids = [e for e in self.entities.values() if e.solid and e.alive]
        for ent in list(self.entities.values()):
            if ent.alive:
                ent.update(dt, solids)
        for ent in list(self.entities.values()):
            if ent.alive and ent.on_collide:
                for other in list(self.entities.values()):
                    if other is not ent and other.alive and ent.collides_with(other):
                        ent.on_collide(ent, other)
        # Se borra al final para no modificar la lista mientras se recorre
        self.entities = {n: e for n, e in self.entities.items() if e.alive}
        for system in self.systems:
            system.update(dt)

    def render(self, scr, camera: Camera = None):
        offset = camera.view if camera else pyg.Vector2(0, 0)
        screen_rect = scr.get_rect()
        for system in self.systems:
            system.render(scr, camera)
        for ent in sorted(self.entities.values(), key=lambda e: e.layer):
            if screen_rect.colliderect(ent.get_rect().move(-offset.x, -offset.y)):
                ent.render(scr, offset)

    def draw_hitboxes(self, scr, camera: Camera):
        for ent in self.entities.values():
            pyg.draw.rect(scr, (0, 255, 0), ent.get_rect().move(-camera.view.x, -camera.view.y), 1)

class Engine:
    def __init__(self, settings: GameSettings, title: str = "Basic 2D Engine"):
        pyg.init()
        self.settings = settings
        self.screen = pyg.display.set_mode((settings.screen_width, settings.screen_height))
        pyg.display.set_caption(title)
        self.input = InputManager()
        self.camera = Camera(settings.screen_width, settings.screen_height)
        self.scene = Scene()
        self.paused = False
        self.debug = False
        self.running = False

    def change_scene(self, scene: Scene):
        self.scene = scene

    def quit(self):
        self.running = False

    def run(self, update=None, draw_ui=None, max_frames: int = None):
        self.running, frames = True, 0
        while self.running:
            # Límite de dt: evita atravesar paredes si el juego se congela
            dt = min(self.settings.FPS_tick() / 1000, 0.05)
            for event in pyg.event.get():
                if event.type == pyg.QUIT:
                    self.quit()
            self.input.update()
            if self.input.is_just_pressed("f1"):
                self.debug = not self.debug
            if self.input.is_just_pressed("p"):
                self.paused = not self.paused
            if not self.paused:
                if update:
                    update(dt)
                self.scene.update(dt)
            self.screen.fill(self.settings.BG_Color)
            self.scene.render(self.screen, self.camera)
            if draw_ui:
                draw_ui(self.screen)
            if self.debug:
                self.scene.draw_hitboxes(self.screen, self.camera)
                info = f"FPS {self.settings.clock.get_fps():.0f}  entidades {len(self.scene.entities)}"
                Assets.text(self.screen, info, (10, self.settings.screen_height - 25))
            if self.paused:
                Assets.text(self.screen, "PAUSA", (self.settings.screen_width // 2 - 60, 40), 64)
            self.settings.display_flip()
            frames += 1
            if max_frames and frames >= max_frames:
                self.quit()
        pyg.quit()
        # Las superficies y fuentes dejan de ser válidas tras pyg.quit
        Assets.images.clear(); Assets.sounds.clear(); Assets.fonts.clear()
