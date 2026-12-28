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

class Entity:
    def __init__(self, name: str, pos: tuple, shape: str, sizeXY: tuple,
                 velocity: pyg.Vector2 = (0, 0), speed: float = 0, image: str = None, color: tuple = RED):
        self.name = name
        self.pos = pyg.Vector2(pos)
        self.shape = shape
        self.size = sizeXY
        self.velocity = pyg.Vector2(velocity)
        self.speed = speed
        self.geometry = Shape(self.shape, self.pos, self.size)
        self.color = color
        self.image = None
        if image:
            loaded = pyg.image.load(image).convert_alpha()
            self.image = pyg.transform.scale(loaded, sizeXY)

    def update(self, dt: float):
        self.pos += (self.velocity * self.speed) * dt

    def get_rect(self):
        rect = pyg.Rect(self.pos, self.size)
        if self.shape == "Circle" and not self.image:
            radius = self.size[0]
            rect = pyg.Rect(0, 0, radius * 2, radius * 2)
            rect.center = self.pos
        return rect

    def collides_with(self, other: "Entity"):
        return self.get_rect().colliderect(other.get_rect())

    def render(self, screen: pyg.Surface):
        if self.image:
            screen.blit(self.image, self.pos)
        else:
            self.geometry.generate(screen, pyg.Color(self.color))

class InputManager:
    def __init__(self):
        self.keypress = pyg.key.get_pressed()
        self.keyjustp = pyg.key.get_just_pressed()
        self.keyjustr = pyg.key.get_just_released()
        self.binds:dict = {}
    
    def bind(self, new:str, old:str):
        if not new in self.binds:
            self.binds[new] = old
        else:
            print("This bind is already exists.")
    
    def unbind(self, key:str):
        if key in self.binds:
            self.binds.pop(key)
        else:
            print("This bind is doesn't exists.")
        
    def get_binds(self):
        return self.binds
    
    def update(self):
        self.keypress = pyg.key.get_pressed()
        self.keyjustp = pyg.key.get_just_pressed()
        self.keyjustr = pyg.key.get_just_released()

    def is_pressed(self, keyp:str):
        key = None
        if keyp in self.binds:
            key = pyg.key.key_code(self.binds[keyp])
        else:
            key = pyg.key.key_code(keyp)
        return self.keypress[key]
    
    def is_just_pressed(self, keyp: str):
        key = pyg.key.key_code(self.binds.get(keyp, keyp))
        return self.keyjustp[key]

    def is_just_released(self, keyp: str):
        key = pyg.key.key_code(self.binds.get(keyp, keyp))
        return self.keyjustr[key]

class Scene:
    def __init__(self):
        self.scenes = {}
        
    def add_entity(self, ent:Entity):
        self.scenes[ent.name] = ent
    
    def remove_entity(self, ent_name:str):
        if ent_name in self.scenes:
            self.scenes.pop(ent_name)
        else:
            print("This entity doesn't exists in entity list")
    
    def update(self,dt):
        for i in self.scenes:
            self.scenes[i].update(dt)
    
    def render(self,scr):
        for i in self.scenes:
            self.scenes[i].render(scr)
    