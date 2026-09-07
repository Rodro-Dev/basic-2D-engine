import pygame as pyg

WIDTH = 1280
HEIGHT = 720
FPS = 60
delta_ = 0
RED = (255,0,0)
player_speed = 320.0
Vector2D = lambda x,y: pyg.Vector2((x,y))

class Shape:
    def __init__(self, shape:str, pos: pyg.Vector2, size: tuple):
        self.shape = shape
        self.size = size
        self.pos = pos
    
    def generate(self,surface,coloros:pyg.Color):
        match self.shape:
            case "Rect":
                form = pyg.Rect(self.size,self.pos)
                pyg.draw.rect(surface,coloros,form)
            case "Circle":
                pyg.draw.circle(surface,coloros,self.pos, self.size[0])
        return None

class Entity:
    def __init__(self, name:str, pos: tuple, shape:str, sizeXY: tuple, velocity: pyg.Vector2 = 0, speed:float = 0):
        self.name = name
        self.pos = pyg.Vector2(pos)
        self.shape = shape
        self.size = sizeXY
        self.velocity = pyg.Vector2(velocity)
        self.speed = speed

    def update(self, dt:float):
        print(type(self.velocity), self.velocity)
        print(type(self.speed), self.speed)
        self.pos += (self.velocity * self.speed) * dt

    def render(self, screen:pyg.Surface):
        geometry = Shape(self.shape,self.pos,self.size)
        geometry.generate(screen,pyg.Color(RED))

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
    
    def is_just_pressed(self, keyp:str):
        key = pyg.key.key_code(keyp)
        if not key:
            key = pyg.key.key_code(self.binds[keyp])
        return self.keyjustp[key]
    
    def is_just_released(self, keyp:str):
        key = pyg.key.key_code(keyp)
        if not key:
            key = pyg.key.key_code(self.binds[keyp])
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
            self.scenes[i].velocity = Vector2D(0,0)
            self.scenes[i].update(dt)
    
    def render(self,scr):
        for i in self.scenes:
            self.scenes[i].render(scr)

def ready() -> None:
    pyg.init()
    screen = pyg.display.set_mode((WIDTH, HEIGHT))
    pyg.display.set_caption("Basic 2D Engine")
    
    process(screen)

def process(screen: pyg.Surface):
    running = True
    global delta_
    global player_speed
    clock = pyg.time.Clock()
    Input = InputManager()
    player = Entity("Player",(WIDTH/2,HEIGHT/2),'Rect', (60,20), speed=320)
    scene = Scene()
    scene.add_entity(player)
    Input.bind("UP","w")
    Input.bind("DOWN","s")
    Input.bind("Right","d")
    Input.bind("Left","a")
    
    while running:
        delta_ = clock.tick(FPS) / 1000
        
        for event in pyg.event.get():
            if event.type == pyg.QUIT:
                running = False
        
        Input.update()
        scene.update(delta_)
        
        if Input.is_pressed("UP"):
            player.velocity = Vector2D(0,-1)
        if Input.is_pressed("DOWN"):
            player.velocity = Vector2D(0,1)
        if Input.is_pressed("Left"):
            player.velocity = Vector2D(-1,0)
        if Input.is_pressed("Right"):
            player.velocity = Vector2D(1,0)

        screen.fill((30, 30, 30))
        scene.render(screen)
        pyg.display.flip()

        clock.tick(FPS)
    
    pyg.quit()

if __name__ == "__main__":
    ready()
    