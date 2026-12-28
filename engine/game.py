import pygame as pyg
from engine import GameSettings, InputManager, Entity, Scene, Vector2D

WIDTH = 1280
HEIGHT = 720

def main():
    pyg.init()
    screen = pyg.display.set_mode((WIDTH, HEIGHT))
    pyg.display.set_caption("Basic 2D Engine")

    settings = GameSettings(WIDTH, HEIGHT, 60)
    Input = InputManager()
    player = Entity("Player", (WIDTH/2, HEIGHT/2), "Rect", (45, 80), speed=320)
    scene = Scene()
    scene.add_entity(player)

    running = True
    while running:
        dt = settings.FPS_tick() / 1000

        for event in pyg.event.get():
            if event.type == pyg.QUIT:
                running = False

        Input.update()
        player.velocity = Vector2D(Input.is_pressed("d") - Input.is_pressed("a"),
                                   Input.is_pressed("s") - Input.is_pressed("w"))
        if player.velocity:
            player.velocity.normalize_ip()
        scene.update(dt)

        screen.fill(settings.BG_Color)
        scene.render(screen)
        settings.display_flip()

    pyg.quit()

if __name__ == "__main__":
    main()