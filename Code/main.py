import pygame
from os.path import join

from random import randint, uniform

class Player(pygame.sprite.Sprite):
    def __init__(self, groups):
        super().__init__(groups)
        self.image = pygame.image.load(join('Images', 'player.png')).convert_alpha()
        self.rect = self.image.get_rect(center = (WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2))
        self.pos = pygame.Vector2(self.rect.center)
        self.direction = pygame.Vector2()
        self.speed = 300

        # Cooldown
        self.can_shoot = True
        self.laser_shoot_time = 0
        self.cooldown_duration = 400

        # Mask
        self.mask = pygame.mask.from_surface(self.image)

    def laser_timer(self):
        if not self.can_shoot:
            current_time = pygame.time.get_ticks()
            if current_time - self.laser_shoot_time >= self.cooldown_duration:
                self.can_shoot = True

    def update(self, dt):
        keys = pygame.key.get_pressed()
        self.direction.x = int(keys[pygame.K_RIGHT]) - int(keys[pygame.K_LEFT])
        self.direction.y = int(keys[pygame.K_DOWN]) - int(keys[pygame.K_UP])
        self.direction = self.direction.normalize() if self.direction else self.direction
        self.pos += self.speed * self.direction * dt
        self.rect.center = round(self.pos.x), round(self.pos.y)
        self.laser_timer()

class Star(pygame.sprite.Sprite):
    def __init__(self, groups, surf):
        super().__init__(groups)
        self.image = surf
        self.rect = self.image.get_rect(center = (randint(0, WINDOW_WIDTH),randint(0, WINDOW_HEIGHT)))

class Laser(pygame.sprite.Sprite):
    def __init__(self, surf, pos, groups):
        super().__init__(groups)
        self.image = surf
        self.rect = self.image.get_rect(midbottom = pos)
        self.pos = pygame.Vector2(self.rect.topleft)

    def update(self, dt):
        self.pos.y -= 800 * dt
        self.rect.y = round(self.pos.y)
        if self.rect.bottom < 0:
            self.kill()

class Meteor(pygame.sprite.Sprite):
    def __init__(self, surf, pos, groups):
        super().__init__(groups)
        self.original_surf = surf
        self.image = surf
        self.rect = self.image.get_rect(center = pos)
        self.pos = pygame.Vector2(self.rect.center)
        self.start_time = pygame.time.get_ticks()
        self.lifetime = 3000
        self.direction = pygame.Vector2(uniform(-0.5, 0.5),1)
        self.speed = randint(400, 500)
        self.rotation_speed = randint(40, 800)
        self.rotation = 0

    def update(self, dt):
        self.pos += self.direction * self.speed * dt
        self.rect.center = round(self.pos.x), round(self.pos.y)
        if pygame.time.get_ticks() - self.start_time >= self.lifetime:
            self.kill()

        # Rotation
        self.rotation += self.rotation_speed * dt
        self.image = pygame.transform.rotozoom(self.original_surf, self.rotation, 1)
        self.rect = self.image.get_rect(center = self.rect.center)

class AnimatedExplosion(pygame.sprite.Sprite):
    def __init__(self, frames, pos, groups):
        super().__init__(groups)
        self.frames = frames
        self.frame_index = 0
        self.image = self.frames[self.frame_index]
        self.rect = self.image.get_rect(center = pos)

    def update(self, dt):
        self.frame_index += 50 * dt
        if self.frame_index < len(self.frames):
            self.image = self.frames[int(self.frame_index) % len(self.frames)]
        else:
            self.kill()

def collisions():
    global running

    collision_sprites = pygame.sprite.spritecollide(player, meteor_sprites, True, pygame.sprite.collide_mask)
    if collision_sprites:
        print(collision_sprites[0])
        running = False

    for laser in laser_sprites:
        collided_sprites = pygame.sprite.spritecollide(laser, meteor_sprites, True)
        if collided_sprites:
            laser.kill()
            AnimatedExplosion(explosion_frames, laser.rect.midtop, all_sprites)
            explosion_sound.play()

def display_score():
    current_time = pygame.time.get_ticks() // 100
    text_surf = font.render(str(current_time), True, (240,240,240))
    text_rect = text_surf.get_rect(midbottom = (WINDOW_WIDTH / 2, WINDOW_HEIGHT - 50))
    display_surface.blit(text_surf, text_rect)
    pygame.draw.rect(display_surface, 'white', text_rect.inflate(20, 10).move(0, -8), 5, 10)

# General Setup
pygame.init()
WINDOW_WIDTH, WINDOW_HEIGHT = 1280, 720
display_surface = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("My PyGame Space Shooter")
running = True
clock = pygame.time.Clock()

# Import
meteor_surf = pygame.image.load(join('Images', 'meteor.png')).convert_alpha()
star_surf = pygame.image.load(join('Images', 'star.png')).convert_alpha()
laser_surf = pygame.image.load(join('Images', 'laser.png')).convert_alpha()
font = pygame.font.Font(join('Images', 'Oxanium-Bold.ttf'), 40)
explosion_frames = [pygame.image.load(join('Images', 'explosion', f'{i}.png')).convert_alpha() for i in range(21)]

try:
    pygame.mixer.init()
    laser_sound = pygame.mixer.Sound(join('Audio', 'laser.wav'))
    laser_sound.set_volume(0.4)
    explosion_sound = pygame.mixer.Sound(join('Audio', 'explosion.wav'))
    game_music = pygame.mixer.Sound(join('Audio', 'game_music.wav'))
    game_music.set_volume(0.4)
    game_music.play(loops = -1)
except pygame.error:
    print("Warning: Audio system not available. Running in silent mode.")
    class DummySound:
        def play(self): pass
    laser_sound = DummySound()
    explosion_sound = DummySound()
    game_music = DummySound()


# Sprites
all_sprites = pygame.sprite.Group()
meteor_sprites = pygame.sprite.Group()
laser_sprites = pygame.sprite.Group()
for i in range(20):
    Star(all_sprites, star_surf)
player = Player(all_sprites)

# Custom Events -> Meteor Event
meteor_event = pygame.event.custom_type()
pygame.time.set_timer(meteor_event, 500)

while running:
    dt = clock.tick() / 1000
    # Event loop
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and player.can_shoot:
                Laser(laser_surf, player.rect.midtop, (all_sprites, laser_sprites))
                player.can_shoot = False
                player.laser_shoot_time = pygame.time.get_ticks()
                laser_sound.play()
        if event.type == meteor_event:
            x, y = randint(0, WINDOW_WIDTH), randint(-200, -100)
            Meteor(meteor_surf, (x, y), (all_sprites, meteor_sprites))

    all_sprites.update(dt)
    collisions()

    # Draw the game
    display_surface.fill("#3a2e3f")
    all_sprites.draw(display_surface)

    display_score()
    pygame.display.update()

pygame.quit()