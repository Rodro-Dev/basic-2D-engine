import os
import sys
import pygame as pyg
from engine import Engine, GameSettings, Scene, Entity, ParticleSystem, Assets, Vector2D

WIDTH, HEIGHT, TILE = 1280, 720, 40

LEVEL = ["#" * 50] + ["#" + " " * 48 + "#"] * 22 + ["#" * 50]

def build_level(engine: Engine):
    scene = Scene()
    state = {"score": 0}
    scene.add_tilemap(LEVEL, TILE)

    image = {"idle": ["player.png"], "walk": ["player.png"]} if os.path.exists("player.png") else None
    player = scene.add_entity(Entity("Player", (600, 400), "Rect", (45, 80), speed=320,
                                     animations=image, layer=10))
    scene.add_entity(Entity("Wall", (800, 300), "Rect", (50, 150), solid=True))

    # Gravedad: una caja que cae sobre una plataforma
    scene.add_entity(Entity("Platform", (200, 600), "Rect", (240, 30), color=(120, 90, 60), solid=True))
    scene.add_entity(Entity("Crate", (290, 100), "Rect", (50, 50), color=(200, 140, 60),
                            gravity=900, solid=True))

    dust = scene.add_particles(ParticleSystem(color=(190, 170, 130), size=7, speed=90,
                                              gravity=(0, 250), shape="Circle"))
    sparks = scene.add_particles(ParticleSystem(color=(255, 220, 60), size=6, speed=220,
                                                spread=360, lifetime=0.6))

    def add_coin(pos):
        scene.add_entity(Entity("Coin", pos, "Circle", (12, 12), color=(255, 210, 0), tags=("coin",)))

    for pos in [(400, 300), (1000, 500), (1400, 250), (1700, 700), (900, 800)]:
        add_coin(pos)

    def collect(me, other):
        if "coin" in other.tags:
            other.kill()
            state["score"] += 1
            sparks.emit(other.pos, 30)
            engine.camera.shake(5, 0.15)
            Assets.play("coin.wav")  # opcional
            spot = Vector2D(*other.pos)
            scene.timers.after(3, lambda: add_coin(spot))  # reaparece

    player.on_collide = collect

    def update(dt):
        inp = engine.input
        for key, mode in (("1", "fixed"), ("2", "deadzone"), ("3", "smooth")):
            if inp.is_just_pressed(key):
                engine.camera.mode = mode

        player.velocity = Vector2D(inp.axis("left", "right"), inp.axis("up", "down"))
        if player.velocity:
            player.velocity.normalize_ip()
            dust.direction = -player.velocity + (0, -0.5)
            dust.emit_rate(player.get_rect().midbottom, 35, dt)
        if inp.mouse_click[0]:
            sparks.emit(engine.camera.screen_to_world(inp.mouse_pos), 40)
        if inp.is_just_pressed("space"):
            crate = scene.get("Crate")
            crate.jump(500)
        if inp.is_just_pressed("r"):
            start()
            return
        engine.camera.follow(player, dt)

    def draw_ui(screen):
        Assets.text(screen, f"Monedas: {state['score']}", (60, 55), 36)
        Assets.text(screen, "WASD/flechas mover | 1-3 camara | clic chispas | espacio saltar caja | "
                            "P pausa | F1 debug | R reiniciar", (60, 90))

    def start():
        # Reiniciar = construir una escena nueva
        new_update, new_ui, new_scene = build_level(engine)
        engine.change_scene(new_scene)
        engine.callbacks = (new_update, new_ui)

    return update, draw_ui, scene

def main(max_frames=None):
    engine = Engine(GameSettings(WIDTH, HEIGHT, 60, (20, 20, 30)))
    for action, keys in {"left": ("a", "left"), "right": ("d", "right"),
                         "up": ("w", "up"), "down": ("s", "down")}.items():
        engine.input.bind(action, *keys)
    engine.camera.bounds = pyg.Rect(0, 0, len(LEVEL[0]) * TILE, len(LEVEL) * TILE)
    update, draw_ui, scene = build_level(engine)
    engine.change_scene(scene)
    engine.callbacks = (update, draw_ui)
    engine.run(lambda dt: engine.callbacks[0](dt), lambda s: engine.callbacks[1](s), max_frames)

def run_tests():
    pyg.init()
    pyg.display.set_mode((100, 100))

    scene = Scene()
    scene.add_tilemap(["   #", "   #", "####"], 40)
    box = scene.add_entity(Entity("Box", (10, 0), "Rect", (20, 20), gravity=900))
    for _ in range(120):
        scene.update(1 / 60)
    assert box.on_ground and box.get_rect().bottom == 80, "gravedad"
    box.velocity, box.speed = Vector2D(1, 0), 300
    for _ in range(60):
        scene.update(1 / 60)
    assert box.get_rect().right == 120, "colision"
    box.jump(300)
    scene.update(1 / 60)
    assert box.pos.y < 60, "salto"

    other = scene.add_entity(Entity("Box", (0, 0), "Rect", (5, 5), tags=("x",)))
    assert other.name != "Box" and scene.find("x") == [other], "nombres y tags"
    other.kill()
    scene.update(0)
    assert scene.find("x") == [], "borrado"

    hits = []
    scene.timers.after(1, lambda: hits.append(1))
    scene.update(0.5)
    assert not hits
    scene.update(0.6)
    assert hits == [1], "timer"

    system = ParticleSystem(max_particles=10)
    system.emit((0, 0), 50)
    assert len(system.particles) == 10, "limite de particulas"
    system.update(1)
    assert not system.particles, "lifetime"
    pyg.quit()
    print("Todos los tests pasaron")

if __name__ == "__main__":
    run_tests() if "--test" in sys.argv else main()
