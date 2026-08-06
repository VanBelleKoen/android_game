import pygame
import random
from constants import SCREEN_HEIGHT, SCREEN_WIDTH
from logger import log_state, log_event
from game_score import load_highscore, save_score
from player import Player
from asteroid import Asteroid
from shot import Shot
from asteroidField import AsteroidField
import sys


def main():
    pygame.init()
    font = pygame.font.Font(None, 32)
    stars = [
        (
            random.randint(0, SCREEN_WIDTH),
            random.randint(0, SCREEN_HEIGHT),
            random.choice([1, 1, 1, 2]),
            random.randint(150, 255),
        )
        for _ in range(120)
    ]
    shooting_star = None
    updatable = pygame.sprite.Group()
    drawable = pygame.sprite.Group()
    asteroids = pygame.sprite.Group()
    shots = pygame.sprite.Group()
    Player.containers = (updatable, drawable)
    Asteroid.containers = (asteroids, updatable, drawable)
    AsteroidField.containers = (updatable,)
    Shot.containers = (shots, updatable, drawable)
    asteroid_field = AsteroidField()
    Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
    clock = pygame.time.Clock()
    dt = 0
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    score = 0
    highscore = load_highscore()
    survival_time = 0.0

    def record_score_state():
        nonlocal highscore

        highscore = max(highscore, score)
        save_score(score, highscore)

    def update_shooting_star(dt):
        nonlocal shooting_star

        if shooting_star is None:
            if random.random() < dt * 0.12:
                start_x = random.randint(-120, SCREEN_WIDTH // 2)
                start_y = random.randint(-60, SCREEN_HEIGHT // 3)
                speed = random.randint(700, 1000)
                direction = pygame.Vector2(1, 0.35).normalize()
                shooting_star = {
                    "position": pygame.Vector2(start_x, start_y),
                    "velocity": direction * speed,
                    "life": 0.45,
                }
            return

        shooting_star["position"] += shooting_star["velocity"] * dt
        shooting_star["life"] -= dt

        if (
            shooting_star["life"] <= 0
            or shooting_star["position"].x > SCREEN_WIDTH + 160
            or shooting_star["position"].y > SCREEN_HEIGHT + 160
        ):
            shooting_star = None

    def draw_background(surface):
        surface.fill("black")

        for x, y, radius, brightness in stars:
            color = (brightness, brightness, brightness)
            pygame.draw.circle(surface, color, (x, y), radius)

        if shooting_star is not None:
            head = shooting_star["position"]
            tail = head - shooting_star["velocity"].normalize() * 50
            pygame.draw.line(surface, "white", tail, head, 3)
            pygame.draw.circle(surface, "white", head, 2)

    while True:
        log_state()
        update_shooting_star(dt)
        draw_background(screen)
        for entity in drawable:
            entity.draw(screen)

        highscore_text = font.render(f"Highscore: {highscore}", True, "white")
        highscore_rect = highscore_text.get_rect(
            bottomright=(SCREEN_WIDTH - 12, SCREEN_HEIGHT - 12)
        )
        screen.blit(highscore_text, highscore_rect)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
        updatable.update(dt)

        asteroid_list = asteroids.sprites()
        for index, asteroid in enumerate(asteroid_list):
            for other in asteroid_list[index + 1 :]:
                if asteroid.collides_with(other):
                    asteroid.bounce_off(other)

        survival_time += dt
        while survival_time >= 1:
            score += 1
            survival_time -= 1
            record_score_state()

        for asteroid in asteroids:
            for shot in shots:
                if Asteroid.collides_with(asteroid, shot):
                    asteroid.split()
                    shot.kill()
                    score += 5
                    record_score_state()
                    log_event("asteroid_shot")
            if Asteroid.collides_with(asteroid, pygame.sprite.Group.sprites(drawable)[0]):
                log_event("player_hit")
                record_score_state()
                print("Game Over!")
                sys.exit()
        pygame.display.flip()
        dt = clock.tick(60)/1000


if __name__ == "__main__":
    main()
