import pygame
import math
import random
import threading

pygame.init()

# Constants
WIDTH, HEIGHT = 800, 600
CENTER = (WIDTH // 2, HEIGHT // 2)
FPS = 60

# Colors
BLACK = (0, 0, 0)
GREY = (100, 100, 100)
DARK_GREY = (50, 50, 50)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 255, 255)
YELLOW = (255, 255, 0)

# Directions
DIRECTIONS = ['N', 'S', 'E', 'W']
COLOR_MAP = {'N': RED, 'S': GREEN, 'E': BLUE, 'W': YELLOW}

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Roundabout Simulation with Signals")
clock = pygame.time.Clock()

class Car:
    def __init__(self, direction):
        self.direction = direction
        self.color = COLOR_MAP[direction]
        self.radius = 100
        self.angle = self.entry_angle()
        self.speed = 1.5
        self.inside_roundabout = False
        self.path_decided = False
        self.exit_angle = None
        self.exit_direction = None
        self.exiting = False
        self.stopped = False
        self.set_start_pos()

    def entry_angle(self):
        return {'N': 270, 'E': 180, 'S': 90, 'W': 0}[self.direction]

    def set_start_pos(self):
        offset = 300
        if self.direction == 'N':
            self.pos = [CENTER[0], CENTER[1] - offset]
        elif self.direction == 'S':
            self.pos = [CENTER[0], CENTER[1] + offset]
        elif self.direction == 'E':
            self.pos = [CENTER[0] + offset, CENTER[1]]
        elif self.direction == 'W':
            self.pos = [CENTER[0] - offset, CENTER[1]]

    def can_enter_roundabout(self):
        return signal_controller.is_green(self.direction)

    def get_angle_diff(self, entry, exit):
        order = ['N', 'E', 'S', 'W']
        i = order.index(entry)
        j = order.index(exit)
        diff = (j - i) % 4
        return diff * 90

    def move(self):
        if not self.inside_roundabout:
            stop_distance = 120
            if self.direction == 'N':
                if self.pos[1] + self.speed < CENTER[1] - stop_distance:
                    self.pos[1] += self.speed
                    self.stopped = False
                elif self.can_enter_roundabout():
                    self.inside_roundabout = True
                    self.stopped = False
                else:
                    self.stopped = True
            elif self.direction == 'S':
                if self.pos[1] - self.speed > CENTER[1] + stop_distance:
                    self.pos[1] -= self.speed
                    self.stopped = False
                elif self.can_enter_roundabout():
                    self.inside_roundabout = True
                    self.stopped = False
                else:
                    self.stopped = True
            elif self.direction == 'E':
                if self.pos[0] - self.speed > CENTER[0] + stop_distance:
                    self.pos[0] -= self.speed
                    self.stopped = False
                elif self.can_enter_roundabout():
                    self.inside_roundabout = True
                    self.stopped = False
                else:
                    self.stopped = True
            elif self.direction == 'W':
                if self.pos[0] + self.speed < CENTER[0] - stop_distance:
                    self.pos[0] += self.speed
                    self.stopped = False
                elif self.can_enter_roundabout():
                    self.inside_roundabout = True
                    self.stopped = False
                else:
                    self.stopped = True
        else:
            if not self.path_decided:
                possible_exits = [d for d in DIRECTIONS if d != self.direction]
                self.exit_direction = random.choice(possible_exits)
                self.exit_angle = self.entry_angle() + self.get_angle_diff(self.direction, self.exit_direction)
                self.path_decided = True

            if not self.exiting:
                if self.angle < self.exit_angle:
                    self.angle += self.speed
                    rad = math.radians(self.angle)
                    self.pos[0] = CENTER[0] + math.cos(rad) * self.radius
                    self.pos[1] = CENTER[1] + math.sin(rad) * self.radius
                else:
                    self.exiting = True
            else:
                rad = math.radians(self.exit_angle)
                self.pos[0] += math.cos(rad) * self.speed
                self.pos[1] += math.sin(rad) * self.speed

    def draw(self):
        pygame.draw.rect(screen, self.color, (*self.pos, 6, 6))

    def is_off_screen(self):
        x, y = self.pos
        return x < -20 or x > WIDTH + 20 or y < -20 or y > HEIGHT + 20

class SignalController:
    def __init__(self):
        self.green_directions = ['N', 'S']
        self.change_interval = 200  # frames
        self.timer = 0

    def update(self):
        self.timer += 1
        if self.timer >= self.change_interval:
            self.timer = 0
            if self.green_directions == ['N', 'S']:
                self.green_directions = ['E', 'W']
            else:
                self.green_directions = ['N', 'S']

    def is_green(self, direction):
        return direction in self.green_directions

    def draw_signals(self):
        radius = 10
        offset = 220
        for direction in DIRECTIONS:
            color = GREEN if self.is_green(direction) else RED
            if direction == 'N':
                pos = (CENTER[0], CENTER[1] - offset)
            elif direction == 'S':
                pos = (CENTER[0], CENTER[1] + offset)
            elif direction == 'E':
                pos = (CENTER[0] + offset, CENTER[1])
            elif direction == 'W':
                pos = (CENTER[0] - offset, CENTER[1])
            pygame.draw.circle(screen, color, pos, radius)

signal_controller = SignalController()
cars = []

def spawn_cars():
    while True:
        pygame.time.wait(random.randint(300, 800))
        direction = random.choice(DIRECTIONS)
        cars.append(Car(direction))

threading.Thread(target=spawn_cars, daemon=True).start()

running = True
while running:
    screen.fill(BLACK)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    pygame.draw.rect(screen, GREY, (CENTER[0] - 40, 0, 80, HEIGHT))
    pygame.draw.rect(screen, GREY, (0, CENTER[1] - 40, WIDTH, 80))
    pygame.draw.circle(screen, DARK_GREY, CENTER, 100)

    for i in range(0, 360, 15):
        rad = math.radians(i)
        x = CENTER[0] + math.cos(rad) * 100
        y = CENTER[1] + math.sin(rad) * 100
        pygame.draw.circle(screen, WHITE, (int(x), int(y)), 2)

    # Draw stop lines
    stop_length = 40
    stop_thickness = 2
    pygame.draw.line(screen, WHITE, (CENTER[0] - stop_length, CENTER[1] - 120), (CENTER[0] + stop_length, CENTER[1] - 120), stop_thickness)  # N
    pygame.draw.line(screen, WHITE, (CENTER[0] - stop_length, CENTER[1] + 120), (CENTER[0] + stop_length, CENTER[1] + 120), stop_thickness)  # S
    pygame.draw.line(screen, WHITE, (CENTER[0] + 120, CENTER[1] - stop_length), (CENTER[0] + 120, CENTER[1] + stop_length), stop_thickness)  # E
    pygame.draw.line(screen, WHITE, (CENTER[0] - 120, CENTER[1] - stop_length), (CENTER[0] - 120, CENTER[1] + stop_length), stop_thickness)  # W

    signal_controller.update()
    signal_controller.draw_signals()

    for car in cars:
        car.move()
        car.draw()

    cars = [car for car in cars if not car.is_off_screen()]

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()