import pygame as pg
from pygame.sprite import Sprite
from settings import *
from utils import *
from os import path
import random
# from main import __init__


vec = pg.math.Vector2


# create player class with Sprite as super Class

def collide_hit_rect(one, two):
    return one.hit_rect.colliderect(two.rect)

# this function checks for x and y collision in sequence and sets the position based on collision direction
def collide_with_walls(sprite, group, dir):
    if dir == 'x':
        hits = pg.sprite.spritecollide(sprite, group, False, collide_hit_rect)
        if hits:
            # print("collided with wall from x dir")
            if hits[0].rect.centerx > sprite.hit_rect.centerx:
                sprite.pos.x = hits[0].rect.left - sprite.hit_rect.width / 2
            if hits[0].rect.centerx < sprite.hit_rect.centerx:
                sprite.pos.x = hits[0].rect.right + sprite.hit_rect.width / 2
            sprite.vel.x = 0
            sprite.hit_rect.centerx = sprite.pos.x
    if dir == 'y':
        hits = pg.sprite.spritecollide(sprite, group, False, collide_hit_rect)
        if hits:
            # print("collided with wall from y dir")
            if hits[0].rect.centery > sprite.hit_rect.centery:
                sprite.pos.y = hits[0].rect.top - sprite.hit_rect.height / 2
            if hits[0].rect.centery < sprite.hit_rect.centery:
                sprite.pos.y = hits[0].rect.bottom + sprite.hit_rect.height / 2
            sprite.vel.y = 0
            sprite.hit_rect.centery = sprite.pos.y

class Player(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites
        Sprite.__init__(self, self.groups)
        self.game = game
        #making player icon
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "sprite_sheet.png"))
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image = self.spritesheet.get_image(0,0,TILESIZE, TILESIZE)
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
        # player montion atribbutes
        self.vel = vec(0,0)
        self.acc = vec(0,0)
        self.pos = vec(x,y) * TILESIZE
        self.hit_rect = PLAYER_HIT_RECT
        self.current_frame = 0
        self.last_update = 0
        self.jumping = False
        self.moving = False
        self.cofric = PLAYER_FRIC
        self.blocks = 0
        print("player instance created")
        self.load_images()
    # gets player input
    def get_keys(self):
        #gets keys from player and such

        self.vel = vec(0, 0)
        keys = pg.key.get_pressed()
        if keys[pg.K_a]:
            self.acc.x = -PLAYER_ACC
        if keys[pg.K_d]:
            self.acc.x = PLAYER_ACC
        if keys[pg.K_w]:
            self.acc.y = -PLAYER_ACC
        if keys[pg.K_s]:
            self.acc.y = PLAYER_ACC

        if keys[pg.K_0]:
                        
                        screen = pg.display.set_mode((WIDTH, HEIGHT))
                        print("test")
                        pg.draw.circle(screen, GRAY, (WIDTH/2,HEIGHT/2), 100, 10)


    def load_images(self):
        self.idle_frames = [self.spritesheet.get_image(0,0, TILESIZE,TILESIZE), self.spritesheet.get_image(32,0, TILESIZE,TILESIZE)]
    def animate(self):
        now = pg.time.get_ticks()
        if not self.jumping and not self.moving:
            # this determines when to display the next frame
            if now - self.last_update > 350:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                bottom = self.rect.bottom
                self.image = self.idle_frames[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom
        elif self.moving:
            if now - self.last_update > 350:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.moving_frames)
                bottom = self.rect.bottom
                self.image = self.moving_frames[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom

        #unused animation script
    def update(self):
        self.animate()
        self.acc = vec(0,0)
        
        self.get_keys()
        self.acc.x += self.vel.x
        self.acc.y += self.vel.y 
        self.vel += self.acc



        # sprite collide function
        self.rect.center = self.pos
        self.pos += self.vel + 0.5 * self.acc
        hits = pg.sprite.spritecollide(self, self.game.all_blocks, True)
        if hits:
            for item in hits:
                self.blocks += 1
                self.game.ore_counts[item.item_type] += 1
                self.game.score += self.game.ore_points[item.item_type]
            self.game.pickup_snd.play()
 

        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.all_walls, 'x')
        self.hit_rect.centery = self.pos.y
        collide_with_walls(self, self.game.all_walls, 'y')
        self.rect.center = self.hit_rect.center
# unused mob class
class Mob(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_mobs
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "sprite_sheet.png"))
        self.image = self.spritesheet.get_image(64,0,TILESIZE, TILESIZE)
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.speed = 100
        self.vel = vec(0,0)
        self.pos = vec(x,y) * TILESIZE
        self.hit_rect = MOB_HIT_RECT
        self.current_frame = 0
        self.last_update = 0
        self.jumping = False
        self.moving = False
        print("player instance created")
        self.load_images()
    def load_images(self):
            self.idle_frames = [self.spritesheet.get_image(64,0, TILESIZE,TILESIZE), self.spritesheet.get_image(96,0, TILESIZE,TILESIZE)]
    def animate(self):
            now = pg.time.get_ticks()
            if not self.jumping and not self.moving:
                # this determines when to display the next frame
                if now - self.last_update > 350:
                    self.last_update = now
                    self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                    bottom = self.rect.bottom
                    self.image = self.idle_frames[self.current_frame]
                    self.rect = self.image.get_rect()
                    self.rect.bottom = bottom
            elif self.moving:
                if now - self.last_update > 350:
                    self.last_update = now
                    self.current_frame = (self.current_frame + 1) % len(self.moving_frames)
                    bottom = self.rect.bottom
                    self.image = self.moving_frames[self.current_frame]
                    self.rect = self.image.get_rect()
                    self.rect.bottom = bottom
    
    def follow(self, obj):
        # make the player follow the given object
        direction = vec(obj.rect.centerx - self.rect.centerx, obj.rect.centery - self.rect.centery)
        if direction.length() > 0:
            direction = direction.normalize()
        self.vel = direction
    # collide with walls and an unfinished camera follow
    def update(self):
        self.animate()
        self.follow(self.game.player)
        self.pos += self.vel * self.speed * self.game.dt
        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.all_walls, 'x')
        self.hit_rect.centery = self.pos.y
        collide_with_walls(self, self.game.all_walls, 'y')
        self.rect.center = self.hit_rect.center

# class Particle(Sprite):
#     def __init__(self,game,x,y):
#         self.groups = game.all_sprites, game.all_particles
#         Sprite.__init__(self, self.groups)
#         self.game = game
#         self.image = pg.Surface((TILESIZE/4, TILESIZE/4))
#         self.image.fill(GREEN)
#         self.rect = self.image.get_rect()
#         self.vel = vec(randint(-180,180),randint(-180,180))
#         self.pos = vec(x,y)
#         self.speed = 1
#         self.rect.center = self.pos
#         self.cooldown = Cooldown()
#         self.cooldown.event_time = floor(pg.time.get_ticks()/1000)
#         print("made particle")
#         print(self.rect.x)
#         print(self.rect.y)
        # updates things in the game such as position
    def update(self):
        self.countdown.ticking()
        self.pos += self.vel * self.speed * self.game.dt
        if self.countdown.delta > 1:
            self.kill()
            print(str(len(self.game.all_particles)))
        self.rect.x = self.pos.x
        self.rect.y = self.pos.y
   
class Wall(Sprite):
    #makes walls
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_walls
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image.fill(GREEN)
        self.rect = self.image.get_rect()
        self.vel = vec(0,0) 
        self.pos = vec(x,y) * TILESIZE
        self.rect.center = self.pos

    # new object type Wall that is green
class Block(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_blocks
        self.item_type = "stone"
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "block.png"))
        self.image = self.spritesheet.get_image(0,0,TILESIZE, TILESIZE)
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
        # self.image.fill(GOLD)
        self.rect = self.image.get_rect()
        self.vel = vec(0,0) 
        self.pos = vec(x,y) * TILESIZE
        self.rect.center = self.pos
# system for making new ore and generating ores
class Ore(Sprite):
    def __init__(self, game, x, y,):
        ore_generator=0
        ore_generator = random.randint(1,1000)
        print(ore_generator)
        if 111 == ore_generator:
            self.item_type = "amethyst"
            self.groups = game.all_sprites, game.all_blocks
            Sprite.__init__(self, self.groups)
            self.game = game
            self.spritesheet = Spritesheet(path.join(self.game.img_dir, "amethyst.png"))
            self.image = self.spritesheet.get_image(0,0,TILESIZE, TILESIZE)
            self.image.set_colorkey(BLACK)
            self.rect = self.image.get_rect()
            self.rect = self.image.get_rect()
            self.vel = vec(0,0) 
            self.pos = vec(x,y) * TILESIZE
            self.rect.center = self.pos        
        elif  110 >= ore_generator >= 101:
            self.item_type = "copper"
            self.groups = game.all_sprites, game.all_blocks
            Sprite.__init__(self, self.groups)
            self.game = game
            self.spritesheet = Spritesheet(path.join(self.game.img_dir, "copper.png"))
            self.image = self.spritesheet.get_image(0,0,TILESIZE, TILESIZE)
            self.image.set_colorkey(BLACK)
            self.rect = self.image.get_rect()
            self.rect = self.image.get_rect()
            self.vel = vec(0,0) 
            self.pos = vec(x,y) * TILESIZE
            self.rect.center = self.pos              
        elif 100 >= ore_generator >= 1:
            self.item_type = "coal"
            self.groups = game.all_sprites, game.all_blocks
            Sprite.__init__(self, self.groups)
            self.game = game
            self.spritesheet = Spritesheet(path.join(self.game.img_dir, "coal.png"))
            self.image = self.spritesheet.get_image(0,0,TILESIZE, TILESIZE)
            self.image.set_colorkey(BLACK)
            self.rect = self.image.get_rect()
            self.rect = self.image.get_rect()
            self.vel = vec(0,0) 
            self.pos = vec(x,y) * TILESIZE
            self.rect.center = self.pos   
        else:
            self.item_type = "stone" #originally was block
            self.groups = game.all_sprites, game.all_blocks
            Sprite.__init__(self, self.groups)
            self.game = game
            self.spritesheet = Spritesheet(path.join(self.game.img_dir, "block.png"))
            self.image = self.spritesheet.get_image(0,0,TILESIZE, TILESIZE)
            self.image.set_colorkey(BLACK)
            self.rect = self.image.get_rect()
            # self.image.fill(GOLD)
            self.rect = self.image.get_rect()
            self.vel = vec(0,0) 
            self.pos = vec(x,y) * TILESIZE
            self.rect.center = self.pos    