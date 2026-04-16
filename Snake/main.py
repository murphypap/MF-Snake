import pygame
from random import randrange, choice
from sys import exit
import os

BASE_PATH = os.path.dirname(__file__)

with open(os.path.join(BASE_PATH, "highest_score"), "r") as fin:
    highest_score = fin.read().strip()
    highest_score = int(highest_score)

pygame.init()
WINDOW_WIDTH, WINDOW_HEIGHT = 800, 600
TILE_SIZE = 40
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("snake")
clock = pygame.time.Clock()

tile_surf_1 = pygame.Surface((TILE_SIZE, TILE_SIZE))
tile_surf_2 = pygame.Surface((TILE_SIZE, TILE_SIZE))
tile_surf_1.fill((165, 210, 160))
tile_surf_2.fill((180, 220, 135))
tiles_surf = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
for x in range(WINDOW_WIDTH // TILE_SIZE):
    for y in range(WINDOW_HEIGHT // TILE_SIZE):
        if (x + y) % 2 == 0:
            tiles_surf.blit(tile_surf_1, (x * TILE_SIZE, y * TILE_SIZE))
        else:
            tiles_surf.blit(tile_surf_2, (x * TILE_SIZE, y * TILE_SIZE))
terrain = [[0 for _ in range(x + 1)] for _ in range(y + 1)]

apple = pygame.image.load(os.path.join(BASE_PATH, "images", "apple.png")).convert_alpha()
apple = pygame.transform.rotozoom(apple, 0, 0.5)
orange = pygame.image.load(os.path.join(BASE_PATH, "images", "orange.png")).convert_alpha()
orange = pygame.transform.rotozoom(orange, 0, 0.5)
watermelon = pygame.image.load(os.path.join(BASE_PATH, "images", "watermelon.png")).convert_alpha()
watermelon = pygame.transform.rotozoom(watermelon, 0, 0.5)
foods = [apple, orange, watermelon]

font = pygame.font.Font(os.path.join(BASE_PATH, "Oxanium-Bold.ttf"), 30)
h_score = font.render(f"Best: {highest_score}", False, (222, 222, 222))
pause_prompt = font.render("Press SPACE to continue", False, (100, 100, 100))
pause_rect = pause_prompt.get_rect(center = (WINDOW_WIDTH / 2, WINDOW_HEIGHT/ 2))
font = pygame.font.Font(os.path.join(BASE_PATH, "Oxanium-Bold.ttf"), 40)
title = font.render("S N A K E", False, (222, 222, 222))
title_rect = title.get_rect()
start_button = font.render("Start", False, (222, 222, 222))
start_rect = start_button.get_rect(center = (WINDOW_WIDTH / 2, 410))
difficult = ["Easy", "Medium", "Hard"]
difficult_index = 0

picture = pygame.image.load(os.path.join(BASE_PATH, "images", "picture.png")).convert()
picture = pygame.transform.rotozoom(picture, 0, 0.5)
picture_rect = picture.get_rect(center = (WINDOW_WIDTH / 2, 240))

snake_head = pygame.image.load(os.path.join(BASE_PATH, "images", "head.png")).convert_alpha()
snake_head = pygame.transform.scale(snake_head, (40, 40))

class Player():
    def __init__(self):
        self.snake_surf = pygame.Surface((TILE_SIZE, TILE_SIZE))
        self.snake_surf.fill((71, 115, 212))
        self.snake_head = [snake_head, 
                           pygame.transform.rotate(snake_head, 90), 
                           pygame.transform.rotate(snake_head, 180), 
                           pygame.transform.rotate(snake_head, 270)]
        self.direction = [choice([-1, 1]), 0]
        self.head_index = 3 if self.direction[0] == 1 else 1
        self.speed = (3 - difficult_index) * 100
        self.length = 2
        start_x = (WINDOW_WIDTH // TILE_SIZE) // 2 - 1
        start_y = (WINDOW_HEIGHT // TILE_SIZE) // 2
        self.body = [[start_x - 1, start_y], [start_x, start_y]] if self.direction[0] == 1 else [[start_x + 1, start_y], [start_x, start_y]]
        self.head_pos = self.body[1]
        self.grow = False

        self.screen = pygame.display.get_surface()

        self.move_time = pygame.event.custom_type()
        pygame.time.set_timer(self.move_time, self.speed)

    def update(self, keys):
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.direction = [1, 0]
            self.head_index = 3
        elif keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.direction = [-1, 0]
            self.head_index = 1
        elif keys[pygame.K_s] or keys[pygame.K_DOWN]:
            self.direction = [0, 1]
            self.head_index = 2
        elif keys[pygame.K_w] or keys[pygame.K_UP]:
            self.direction = [0, -1]
            self.head_index = 0

    def move(self, events):
        global running
        for event in events:
            if event.type == self.move_time:
                new_x = self.body[len(self.body) - 1][0] + self.direction[0]
                new_y = self.body[len(self.body) - 1][1] + self.direction[1]
                for step in self.body:
                    if step[0] == new_x and step[1] == new_y:
                        running = False
                self.body.append([new_x, new_y])
                self.head_pos = [new_x, new_y]
                if not (0 <= self.body[len(self.body) - 1][0] <= len(terrain[0]) - 1 and 0 <= self.body[len(self.body) - 1][1] <= len(terrain) - 1):
                    running = False
                    return
                terrain[new_y][new_x] = 1
                if self.grow:
                    self.length += 1
                    self.grow = False
                else:
                    old_pos = self.body.pop(0)
                    terrain[old_pos[1]][old_pos[0]] = 0
    
    def draw(self):
        for y in range(len(terrain)):
            for x in range(len(terrain[y])):
                if terrain[y][x] == 1:
                    self.screen.blit(self.snake_surf, (x * TILE_SIZE, y * TILE_SIZE))
        screen.blit(self.snake_head[self.head_index], (self.head_pos[0] * TILE_SIZE, self.head_pos[1] * TILE_SIZE))

class Food(pygame.sprite.Sprite):
    all_food = []
    def __init__(self, group):
        super().__init__(group)
        self.image = choice(foods)
        self.pos = pygame.Vector2(randrange(len(terrain[0])), randrange(len(terrain)))
        while self.pos in Food.all_food:
            self.pos = pygame.Vector2(randrange(len(terrain[0])), randrange(len(terrain)))
        if self.pos in snake.body:
            self.kill()
            return
        self.rect = self.image.get_rect(topleft = self.pos * TILE_SIZE)
        Food.all_food.append(self.pos)

    def update(self):
        if self.pos in snake.body:
            snake.grow = True
            Food.all_food.remove(self.pos)
            self.kill()

running = True
while running:
    dt = clock.tick(60) / 1000

    mouse_x, mouse_y = pygame.mouse.get_pos()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            pygame.quit()
            exit()
        if 348 <= mouse_x <= 452 and 380 <= mouse_y <= 433:
            start_color = (240, 240, 240)
            if event.type == pygame.MOUSEBUTTONDOWN:
                running = False
        else:
            start_color = (222, 222, 222)

        if 348 <= mouse_x <= 452 and 470 <= mouse_y <= 523:
            difficult_color = (240, 240, 240)
            if event.type == pygame.MOUSEBUTTONDOWN:
                difficult_index += 1
                difficult_index = difficult_index % len(difficult)
        else:
            difficult_color = (222, 222, 222)

        if event.type == pygame.KEYDOWN:
            running = False

    keys = pygame.key.get_pressed()
    screen.blit(tiles_surf, (0, 0))
    screen.blit(title, (WINDOW_WIDTH / 2 - title_rect.w / 2, WINDOW_HEIGHT / 8))
    screen.blit(start_button, start_rect)
    pygame.draw.rect(screen, start_color, start_rect.inflate(15, 5).move(0, -5), 5, 10)
    screen.blit(h_score, (WINDOW_WIDTH / 6000 * 3999, WINDOW_HEIGHT / 30))
    screen.blit(picture, picture_rect)
    difficulty_button = font.render(f"{difficult[difficult_index]}", False, (222, 222, 222))
    difficulty_rect = difficulty_button.get_rect(center = (WINDOW_WIDTH / 2, 500))
    screen.blit(difficulty_button, difficulty_rect)
    pygame.draw.rect(screen, difficult_color, difficulty_rect.inflate(15, 5).move(0, -5), 5, 10)

    pygame.display.flip()

snake = Player()
food_group = pygame.sprite.Group()
food_timer = pygame.event.custom_type()
pygame.time.set_timer(food_timer, 500)
pause = False
running = True
while running:
    dt = clock.tick(60) / 1000

    events = pygame.event.get()
    for event in events:
        if event.type == pygame.QUIT:
            running = False
        if event.type == food_timer:
            if len(Food.all_food) <= 14 and not pause:
                Food(food_group)
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if pause == True:
                    pause = False
                else:
                    pause = True

    if not pause:
        keys = pygame.key.get_pressed()
        screen.blit(tiles_surf, (0, 0))
        snake.update(keys)
        snake.move(events)
        snake.draw()
        food_group.update()
        food_group.draw(screen)

        score = font.render(f"{snake.length}", False, (222, 222, 222))
        score_rect = score.get_rect()
        screen.blit(score, (WINDOW_WIDTH / 2 - score_rect.w / 2, 3))
    else:
        screen.blit(pause_prompt, pause_rect)

    pygame.display.flip()

print(f"Your score: {snake.length}")
if snake.length > highest_score:
    with open(os.path.join(BASE_PATH, "highest_score"), "w") as fout:
        fout.write(str(snake.length))

pygame.quit()