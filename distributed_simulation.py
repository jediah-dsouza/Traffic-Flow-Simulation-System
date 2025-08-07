import pygame
import math
import random

# Constants
WIDTH, HEIGHT = 800, 800
CENTER = (WIDTH // 2, HEIGHT // 2)
ROAD_WIDTH = 60
ROUNDABOUT_RADIUS = 100
CAR_SIZE = 10
CAR_SPEED = 2
FPS = 60
SAFE_DISTANCE = 20

# Directions
ENTRIES = ["N", "E", "S", "W"]
ENTRY_POINTS = {
    "N": (CENTER[0], -CAR_SIZE),
    "E": (WIDTH + CAR_SIZE, CENTER[1]),
    "S": (CENTER[0], HEIGHT + CAR_SIZE),
    "W": (-CAR_SIZE, CENTER[1])
}
ENTRY_ANGLES = {
    "N": 270,
    "E": 0,
    "S": 90,
    "W": 180
}

# Colors
BLACK = (20, 20, 20)
GRAY = (100, 100, 100)
DARK_GRAY = (70, 70, 70)
WHITE = (220, 220, 220)
CAR_COLORS = [(255, 0, 0), (0, 255, 0), (255, 255, 0), (0, 200, 200)]

# Pygame setup
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Roundabout Simulation")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 24)

# Logger
traffic_log = {d: 0 for d in ENTRIES}

class Car:
    def __init__(self, entry, exit_):
        self.entry = entry
        self.exit = exit_
        self.color = random.choice(CAR_COLORS)
        self.x, self.y = ENTRY_POINTS[entry]
        self.in_roundabout = False
        self.finished = False

        self.angle = ENTRY_ANGLES[entry]
        self.start_angle = None  # To track when car enters the roundabout
        self.travel_angle = (ENTRY_ANGLES[exit_] - ENTRY_ANGLES[entry]) % 360

        self.radius = ROUNDABOUT_RADIUS
        self.cx, self.cy = CENTER

    def move(self, cars):
        if self.finished:
            return

        if not self.in_roundabout:
            # Move toward center
            dx = self.cx - self.x
            dy = self.cy - self.y
            dist = math.hypot(dx, dy)
            if dist > self.radius:
                self.x += CAR_SPEED * dx / dist
                self.y += CAR_SPEED * dy / dist
            else:
                if self._safe_to_enter(cars):
                    self.in_roundabout = True
                    self.start_angle = self.angle
                    traffic_log[self.entry] += 1
        else:
            # Circular motion
            self.angle = (self.angle + 2) % 360
            traveled = (self.angle - self.start_angle) % 360
            if traveled >= self.travel_angle:
                # Exit
                dx = ENTRY_POINTS[self.exit][0] - self.x
                dy = ENTRY_POINTS[self.exit][1] - self.y
                dist = math.hypot(dx, dy)
                if dist < 5:
                    self.finished = True
                else:
                    self.x += CAR_SPEED * dx / dist
                    self.y += CAR_SPEED * dy / dist
            else:
                rad = math.radians(self.angle)
                self.x = self.cx + self.radius * math.cos(rad)
                self.y = self.cy + self.radius * math.sin(rad)

    def _safe_to_enter(self, cars):
        for c in cars:
            if c.in_roundabout and not c.finished:
                dist = math.hypot(self.x - c.x, self.y - c.y)
                if dist < SAFE_DISTANCE:
                    return False
        return True

    def draw(self, screen):
        pygame.draw.rect(screen, self.color, (int(self.x), int(self.y), CAR_SIZE, CAR_SIZE))

def draw_scene(cars):
    screen.fill(BLACK)

    # Roads
    pygame.draw.rect(screen, GRAY, (CENTER[0] - ROAD_WIDTH // 2, 0, ROAD_WIDTH, HEIGHT))
    pygame.draw.rect(screen, GRAY, (0, CENTER[1] - ROAD_WIDTH // 2, WIDTH, ROAD_WIDTH))

    # Roundabout
    pygame.draw.circle(screen, DARK_GRAY, CENTER, ROUNDABOUT_RADIUS)

    # Entry/Exit lane markers
    pygame.draw.line(screen, WHITE, (CENTER[0], 0), (CENTER[0], CENTER[1] - ROUNDABOUT_RADIUS), 2)
    pygame.draw.line(screen, WHITE, (CENTER[0], HEIGHT), (CENTER[0], CENTER[1] + ROUNDABOUT_RADIUS), 2)
    pygame.draw.line(screen, WHITE, (0, CENTER[1]), (CENTER[0] - ROUNDABOUT_RADIUS, CENTER[1]), 2)
    pygame.draw.line(screen, WHITE, (WIDTH, CENTER[1]), (CENTER[0] + ROUNDABOUT_RADIUS, CENTER[1]), 2)

    # Roundabout dashed line
    for angle in range(0, 360, 15):
        rad = math.radians(angle)
        x = CENTER[0] + int(ROUNDABOUT_RADIUS * math.cos(rad))
        y = CENTER[1] + int(ROUNDABOUT_RADIUS * math.sin(rad))
        pygame.draw.circle(screen, WHITE, (x, y), 2)

    # Draw cars
    for car in cars:
        car.draw(screen)

    # Traffic log
    y_offset = 10
    for d in ENTRIES:
        label = font.render(f"{d}: {traffic_log[d]}", True, WHITE)
        screen.blit(label, (10, y_offset))
        y_offset += 20

    pygame.display.flip()

def main():
    cars = []
    spawn_timer = 0
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        spawn_timer += 1
        if spawn_timer >= FPS * 1.5:
            spawn_timer = 0
            entry = random.choice(ENTRIES)
            exit_ = random.choice([e for e in ENTRIES if e != entry])
            cars.append(Car(entry, exit_))

        for car in cars[:]:
            car.move(cars)
            if car.finished:
                cars.remove(car)

        draw_scene(cars)
        clock.tick(FPS)

    pygame.quit()

main()
