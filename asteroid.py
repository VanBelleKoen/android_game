from circleshape import CircleShape
from constants import LINE_WIDTH, ASTEROID_MIN_RADIUS
import pygame
from logger import log_event
import random

class Asteroid(CircleShape, pygame.sprite.Sprite):
    def __init__(self, x, y, radius):
        super().__init__(x, y, radius)
    
    def draw(self, screen, color="white", position="center", radius=None, line_width=LINE_WIDTH):
        pygame.draw.circle(screen, "white", self.position, self.radius, LINE_WIDTH)
        
    def update(self, dt):
        self.position += self.velocity * dt

    def split(self):
        self.kill()
        if self.radius <= ASTEROID_MIN_RADIUS:
            return
        else:
            log_event("asteroid_split")
            angle_1 = random.uniform(20, 50)
            angle_2 = -angle_1
            velocity_1 = self.velocity.rotate(angle_1) * 1.2
            velocity_2 = self.velocity.rotate(angle_2) * 1.2
            radius = self.radius - ASTEROID_MIN_RADIUS
            asteroid_1 = Asteroid(self.position.x, self.position.y, radius)
            asteroid_1.velocity = velocity_1
            asteroid_2 = Asteroid(self.position.x, self.position.y, radius)
            asteroid_2.velocity = velocity_2
            return
