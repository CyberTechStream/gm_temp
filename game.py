import pygame
from random import randint, choice
pygame.init()

YELLOW = (200, 200, 0)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BLUE = (0, 0, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
FPS = 50

WIDTH, HEIGHT  = 500, 500
screen = pygame.display.set_mode((WIDTH, HEIGHT))

font_big = pygame.font.Font(None, 55)
font_small = pygame.font.Font(None, 35)
clock = pygame.time.Clock()


# Картинки
image_player_run1 = pygame.image.load("DinoRun1.png").convert_alpha()
image_player_run2 = pygame.image.load("DinoRun2.png").convert_alpha()
image_player_jump = pygame.image.load("DinoJump.png").convert_alpha()

image_enemy1 = pygame.image.load("SmallCactus1.png").convert_alpha()
image_enemy2 = pygame.image.load("SmallCactus2.png").convert_alpha()
image_enemy3 = pygame.image.load("SmallCactus3.png").convert_alpha()
image_enemies = [image_enemy1, image_enemy2, image_enemy3]

image_cloud = pygame.image.load("Cloud.png").convert_alpha()
image_ground = pygame.image.load("Track.png").convert_alpha()

# картинка фону
image_bg = pygame.image.load("bg.jpg").convert_alpha()

class Sprite:
    def __init__(self, image, x, y):
        super().__init__()
        self.image = image
        self.rect = pygame.Rect(
            x, y, self.image.get_width(), self.image.get_height()
        )

    def draw(self, screen):
        screen.blit(self.image, (self.rect.left, self.rect.top))

class Player(Sprite):
    GRAVITY = 0.7
    SPEED = 5
    JUMP_VELOCITY = 15

    def __init__(self, x, y):
        super().__init__(image_player_run1, x, y)
        self.start_y = y
        self.velocity = 0
        self.in_air = False

        self.images = (image_player_run1, image_player_run2, image_player_jump)
        self.image = self.images[0]
        self.anim_count = 0
        self.current_image = 0

    def update(self):
        keys = pygame.key.get_pressed()
        
        # Рух вліво/вправо
        if keys[pygame.K_LEFT]:
            self.rect.x -= self.SPEED
        elif keys[pygame.K_RIGHT]:
            self.rect.x += self.SPEED
            
        # Обмеження руху гравця межами екрану
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > WIDTH:
            self.rect.right = WIDTH

        if self.rect.top < 0:
            self.rect.top = 0
        if self.rect.bottom > HEIGHT:
            self.rect.bottom = HEIGHT

        # Натискання пробілу
        if keys[pygame.K_SPACE] and not self.in_air:
            self.velocity = self.JUMP_VELOCITY
            self.in_air = True

        if self.in_air:
            self.rect.y -= self.velocity
            self.velocity -= self.GRAVITY
            if self.rect.y >= self.start_y:
                self.in_air = False
                self.rect.y = self.start_y
        else:
            self.anim_count += 1
            if self.anim_count >= 15:
                self.anim_count = 0
                self.current_image += 1
                if self.current_image > 1:
                    self.current_image = 0
                self.image = self.images[self.current_image]


class SpriteGroup:
    SPEED = 2

    def __init__(self):
        self.sprites = []

    def append(self, x, y, image):
        self.sprites.append(Sprite(image, x, y))

    # Рухаємо всі спрайти вліво, 
    # видаляємо ті, що вийшли за межі екрану
    def update(self):
        deleted = 0
        for s in self.sprites[:]:
            if s.rect.right > 0:
                s.rect.x -= self.SPEED
            else:
                self.sprites.remove(s)
                deleted += 1
        return deleted

    def draw(self, screen):
        for s in self.sprites:
            s.draw(screen)

# Земля. що рухається вліво
class Ground:
    SPEED = 2

    def __init__(self):
        self.image = image_ground
        self.x = 0

    def update(self):
        self.x -= self.SPEED
        if self.x <= -self.image.get_width():
            self.x = 0
            
    def draw(self, screen):
        screen.blit(self.image, (self.x, 460))
        screen.blit(self.image, (self.x + self.image.get_width(), 460))


def reset():
    global player, enemies, clouds, ground, score, game_over, enemy_timer, cloud_timer
    
    game_over = False
    player = Player(100, 380)
    enemies = SpriteGroup()
    clouds = SpriteGroup()
    ground = Ground()
    score = 0
    enemy_timer = 0
    cloud_timer = 0


def spawn_objects():
    global enemy_timer, cloud_timer
    enemy_timer += 1
    cloud_timer += 1

    if enemy_timer >= randint(150, 250):
        enemies.append(500, 400, choice(image_enemies))
        enemy_timer = 0

    if cloud_timer >= randint(80, 160):
        clouds.append(500, randint(20, 300), image_cloud)
        cloud_timer = 0


# Запуск гри
running = True
reset()

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        # Перезапуск гри після завершення
        if game_over and event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
            reset()

    if not game_over:
        player.update()
        clouds.update()
        score += enemies.update() * 100
        ground.update()
        spawn_objects()

        # Перевірка зіткнення гравця з ворогами
        for enemy in enemies.sprites:
            if player.rect.colliderect(enemy.rect):
                game_over = True
                break

    # Малювання об'єктів
    # screen.fill(WHITE)
    screen.blit(image_bg, (0, 0))
    
    ground.draw(screen)
    enemies.draw(screen)
    clouds.draw(screen)
    player.draw(screen)

    # Тест рахунку
    score_text = font_small.render(f"Score: {score}", True, BLACK)
    screen.blit(score_text, (10, 10))

    # Повідомлення про завершення гри
    if game_over:
        text = font_big.render("GAME OVER", True, RED)
        screen.blit(text, (140, 200))

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
