from circleshape import CircleShape
from constants import LINE_WIDTH, ASTEROID_MIN_RADIUS
import pygame
from logger import log_event
import random

class Asteroid(CircleShape, pygame.sprite.Sprite):
    def __init__(self, x, y, radius):
        super().__init__(x, y, radius)
        point_count = random.randint(8, 12)
        angle_step = 360 / point_count
        self.shape_points = []
        base_tones = [
            (112, 103, 92),
            (97, 91, 84),
            (122, 110, 96),
            (88, 83, 79),
        ]
        tone = random.choice(base_tones)
        variation = random.randint(-14, 14)
        self.base_color = tuple(max(45, min(180, channel + variation)) for channel in tone)
        self.outline_color = tuple(max(25, channel - 30) for channel in self.base_color)
        self.crater_color = tuple(max(20, channel - 22) for channel in self.base_color)
        self.crater_highlight = tuple(min(210, channel + 18) for channel in self.base_color)
        self.crater_data = []

        for index in range(point_count):
            angle = angle_step * index
            direction = pygame.Vector2(0, 1).rotate(angle)
            scale = random.uniform(0.7, 1.2)
            self.shape_points.append(direction * self.radius * scale)

        crater_count = random.randint(2, 4)
        for _ in range(crater_count):
            angle = random.uniform(0, 360)
            distance = random.uniform(0.2, 0.6) * self.radius
            offset = pygame.Vector2(1, 0).rotate(angle) * distance
            crater_radius = max(2, int(self.radius * random.uniform(0.12, 0.2)))
            self.crater_data.append((offset, crater_radius))
    
    def draw(self, screen, color="white", position="center", radius=None, line_width=LINE_WIDTH):
        rotation = self.rotation if hasattr(self, "rotation") else 0
        points = [self.position + point.rotate(rotation) for point in self.shape_points]
        pygame.draw.polygon(screen, self.base_color, points)
        pygame.draw.polygon(screen, self.outline_color, points, LINE_WIDTH)

        for crater_offset, crater_radius in self.crater_data:
            crater_center = self.position + crater_offset.rotate(rotation)
            pygame.draw.circle(screen, self.crater_color, crater_center, crater_radius)
            highlight_offset = pygame.Vector2(-crater_radius * 0.2, -crater_radius * 0.2)
            pygame.draw.circle(
                screen,
                self.crater_highlight,
                crater_center + highlight_offset,
                max(1, crater_radius // 3),
            )
        
    def update(self, dt):
        self.position += self.velocity * dt

    def bounce_off(self, other):
        offset = other.position - self.position
        distance = offset.length()
        minimum_distance = self.radius + other.radius

        if distance == 0:
            normal = pygame.Vector2(1, 0)
        else:
            normal = offset / distance

        overlap = minimum_distance - distance
        if overlap > 0:
            separation = normal * (overlap / 2)
            self.position -= separation
            other.position += separation

        relative_velocity = other.velocity - self.velocity
        velocity_along_normal = relative_velocity.dot(normal)

        if velocity_along_normal > 0:
            return

        mass_self = self.radius * self.radius
        mass_other = other.radius * other.radius
        restitution = 0.9

        impulse_strength = (-(1 + restitution) * velocity_along_normal) / (
            (1 / mass_self) + (1 / mass_other)
        )
        impulse = normal * impulse_strength

        self.velocity -= impulse / mass_self
        other.velocity += impulse / mass_other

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
