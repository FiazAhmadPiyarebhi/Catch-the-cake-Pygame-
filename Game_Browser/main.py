
import asyncio
import pygame
import random
import os

# Initialize Pygame
pygame.init()

WIDTH, HEIGHT = 750, 750
FPS = 60

WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Catch the Cake")

clock = pygame.time.Clock()

# Asset paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CATCH_IMG_DIR = os.path.join(BASE_DIR, "catch_img")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")


def asset(filename):
    return os.path.join(CATCH_IMG_DIR, filename)


def assets(filename):
    return os.path.join(ASSETS_DIR, filename)


# Load images
BG = pygame.transform.scale(
    pygame.image.load(asset("background-black.png")).convert(),
    (WIDTH, HEIGHT)
)

CAKE = pygame.image.load(asset("cake.png")).convert_alpha()
BOMB = pygame.image.load(asset("Banana.png")).convert_alpha()
BASKET = pygame.image.load(asset("Basket.png")).convert_alpha()


# Load sounds
pygame.mixer.init()

pickup_sound = pygame.mixer.Sound(
    asset("freesound_community-yummy-82939.ogg")
)

splash_sound = pygame.mixer.Sound(
    asset("splash.ogg")
)

background_music = pygame.mixer.Sound(
    asset("retro-160315.ogg")
)

background_music.set_volume(0.05)


# Player settings
player_vel = 5


# Collision function
def collide(obj1, obj2):
    offset_x = obj2.x - obj1.x
    offset_y = obj2.y - obj1.y

    return obj1.mask.overlap(
        obj2.mask, (offset_x, offset_y)
    ) is not None


# Player class
class Player:

    def __init__(self, x, y, img):
        self.x = x
        self.y = y

        self.img = pygame.transform.scale(img, (200, 120))
        self.mask = pygame.mask.from_surface(self.img)

    def draw(self, window):
        window.blit(self.img, (self.x, self.y))

    def get_width(self):
        return self.img.get_width()

    def get_height(self):
        return self.img.get_height()


# Enemy class
class Enemy:

    def __init__(self, x, y, img):
        self.x = x
        self.y = y

        self.img = img
        self.mask = pygame.mask.from_surface(self.img)

    def move(self, vel):
        self.y += vel

    def draw(self, window):
        window.blit(self.img, (self.x, self.y))

    def get_width(self):
        return self.img.get_width()

    def get_height(self):
        return self.img.get_height()


# Main game
async def main():

    player = Player(300, 630, BASKET)

    lives = 3
    score = 0

    enemy_vel = 2
    wave_length = 5

    enemies = []

    lost = False
    lost_count = 0

    font = pygame.font.SysFont("comicsans", 40)
    main_font = pygame.font.SysFont("comicsans", 50)

    # Start background music
    music_channel = background_music.play(-1)

    def redraw_window():

        WIN.blit(BG, (0, 0))

        lives_label = font.render(
            f"LIVES: {lives}", True, (255, 255, 255)
        )

        score_label = font.render(
            f"Score: {score}", True, (255, 255, 255)
        )

        WIN.blit(lives_label, (10, 0))
        WIN.blit(score_label, (WIDTH - 250, 0))

        player.draw(WIN)

        for enemy in enemies:
            enemy.draw(WIN)

        if lost:
            lost_label = main_font.render(
                "YOU LOST!", True, (255, 255, 255)
            )

            WIN.blit(
                lost_label,
                (
                    WIDTH / 2 - lost_label.get_width() / 2,
                    350
                )
            )

        pygame.display.update()

    while True:

        clock.tick(FPS)

        # Handle events
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                music_channel.stop()
                return False

        # Game over
        if lives <= 0:

            lost = True
            lost_count += 1

            redraw_window()

            if lost_count >= FPS * 3:
                music_channel.stop()
                return True

            await asyncio.sleep(0)
            continue

        # Spawn enemies
        if len(enemies) == 0:

            wave_length += 5

            for i in range(wave_length):

                img = random.choice([CAKE, BOMB])

                enemy = Enemy(
                    random.randrange(50, WIDTH - 100),
                    random.randrange(-1500, -100),
                    img
                )

                enemies.append(enemy)

        # Player movement
        keys = pygame.key.get_pressed()

        if keys[pygame.K_a] and player.x - player_vel + 50 > 0:
            player.x -= player_vel

        if (
            keys[pygame.K_d]
            and player.x + player_vel + player.get_width() - 50 < WIDTH
        ):
            player.x += player_vel

        # Move enemies and check collisions
        for enemy in enemies[:]:

            enemy.move(enemy_vel)

            # Enemy reaches bottom: lose one life
            if enemy.y + enemy.get_height() > HEIGHT:

                lives -= 1
                splash_sound.play()
                enemies.remove(enemy)

            # Catch either cake or banana: gain one point
            elif collide(enemy, player):

                score += 1
                pickup_sound.play()
                enemies.remove(enemy)

        redraw_window()

        # Allow browser to process frames
        await asyncio.sleep(0)


# Main menu
async def main_menu():

    title_font = pygame.font.SysFont("comicsans", 40)

    while True:

        WIN.blit(BG, (0, 0))

        title_label = title_font.render(
            "Press the mouse to begin...",
            True,
            (255, 255, 255)
        )

        WIN.blit(
            title_label,
            (
                WIDTH / 2 - title_label.get_width() / 2,
                350
            )
        )

        pygame.display.update()

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                return

            if event.type == pygame.MOUSEBUTTONDOWN:

                result = await main()

                if result is False:
                    return

        await asyncio.sleep(0)


# Start game
asyncio.run(main_menu())





