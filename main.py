#This file was created by: Miles Anderson
#Content inspired by: Chris Bradfield
# I do solemnly swear to create consise and informitive comments

# The game engine consists of 4 basic components
# Input - keys, buttons, voice, mouse, touch, breath, movement, control stick
# Process - input processed (direction of control, magnitude)
# Output - Draw new frames pixels, sounds, haptics (senses)
# (Store)

# GOALS: mining game, you upgrade gears and finish index of ores
# RULES: mine forever
# FEEDBACK sounds for collecting ores
# FREEDOM: mining and upgrading gears
# help from CS50 and Copilot in understanding concepts and giving examples of code

import pygame as pg
from os import path
from settings import *
from sprites import *
from utils import *


# the game class a blueprint for the whole game...
class Game:
    # 
    def __init__(self):
        pg.init()
        pg.mixer.init()
        self.screen = pg.display.set_mode((WIDTH, HEIGHT))
        print('game class initialized')
        self.clock = pg.time.Clock()
        self.running = True
        self.playing = True
        self.score = 0
        self.highscore = 0
        self.shop_open = False
        self.ore_points = {"stone": 1, "coal": 1, "copper" : 1, 'amethyst':1}
        self.ore_counts = {ore_type: 0 for ore_type in self.ore_points}
        
    
    # loads data for all sprites
    def load_data(self, map):
        self.game_dir = path.dirname(__file__)
        self.game_save_file = path.join(self.game_dir,"highscore.txt")
        self.img_dir = path.join(self.game_dir, 'images')
        ################# sound handling ####################
        self.snd_dir = path.join(self.game_dir, 'sounds')
        self.pickup_snd = pg.mixer.Sound(path.join(self.snd_dir, "block_pickup.mp3"))

        self.map = Map(path.join(self.game_dir, map))

        # want to see if file exists and create if not
        if path.exists(self.game_save_file):
            with open(self.game_save_file, "r", encoding="utf-8") as file:
                saved_data = file.read().splitlines()

            if saved_data:
                self.highscore = int(saved_data[0])
            if len(saved_data) > 1:
                self.ore_counts["stone"] = int(saved_data[1])
            if len(saved_data) > 2:
                self.ore_counts["coal"] = int(saved_data[2])
            if len(saved_data) > 3:
                self.ore_counts["copper"] = int(saved_data[3])
            if len(saved_data) > 4:
                self.ore_counts["amethyst"] = int(saved_data[4])
                #used to save ore counts between runs
       
    def new(self):
        #adds all the differnt things required for the game
        self.load_data('level1.txt')
        self.last_press = 0
        self.all_Ore = pg.sprite.Group()
        self.all_sprites = pg.sprite.Group()
        self.all_walls = pg.sprite.Group()
        self.all_mobs = pg.sprite.Group()
        self.all_blocks = pg.sprite.Group()
        self.all_particles = pg.sprite.Group()
        self.reset_tilemap()

    def reset_tilemap(self):
        #creates a way to reset the mine by reseting the tilemap
        self.all_sprites.empty()
        self.all_walls.empty()
        self.all_mobs.empty()
        self.all_blocks.empty()
        self.all_particles.empty()
        self.all_blocks.empty()
        print(self.map.data)

        # enumerates all differnt types for tilemap
        for row, tiles in enumerate(self.map.data):
            for col, tile in enumerate(tiles):
                if tile == '1':
                    Wall(self, col, row)
                if tile == 'M':
                    Mob(self, col, row)
                if tile == 'C':
                    Block(self, col, row)
                if tile == "T":
                    Ore(self,col,row)
        for row, tiles in enumerate(self.map.data):
            for col, tile in enumerate(tiles):
                if tile == 'P':
                    self.player = Player(self, col, row)

    def run(self):
        while self.running:
            # sets the delta time property and runs the tick function at FPS/1000
            self.dt = self.clock.tick(SPEED) / 1000
            self.events() # this gets player input
            self.update() # this updates the game
            self.draw() # this draws sprites

    def events(self):
        # sets a key to reset the tilemap
        for event in pg.event.get():
            pg.time.get_ticks()
            if pg.time.get_ticks() > 2000 + self.last_press and event.type == pg.KEYDOWN and event.key == pg.K_r:
                self.last_press = pg.time.get_ticks()
                self.reset_tilemap()
            if event.type == pg.KEYDOWN and event.key == pg.K_e:
                self.shop_open = True
            if event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE:
                self.shop_open = False
            if event.type == pg.QUIT:
                # makes it so that your blocks save inbetween tround oiurkjrsdklj kj ikl uil yi 
                with open(self.game_save_file, "w", encoding="utf-8") as file:
                    file.write(f"{self.highscore + self.score}\n")
                    file.write(f"{self.ore_counts['stone']}\n")
                    file.write(f"{self.ore_counts['coal']}\n")
                    file.write(f"{self.ore_counts['copper']}\n ")
                    file.write(f"{self.ore_counts['amethyst']}\n ")
                if self.playing:
                    self.playing = False
                self.running = False
            if (
                self.shop_open
                and event.type == pg.MOUSEBUTTONDOWN
                and event.button == 1
            ):  
                button_rect = pg.Rect(312, 289, 400, 55)
                if button_rect.collidepoint(event.pos) and self.ore_counts['coal'] >= 200:
                    luck_gear = True
                    
                    self.ore_counts['coal'] = self.ore_counts['coal'] - 200
                    print("Clicked the first shop item") 
    # this block of code handles processing of changes based on input
    def update(self):
        if not self.shop_open:
            self.all_sprites.update()
    # draw text on screen anywhere 
    def draw_text(self, text, size, color, x, y):
        font_name = pg.font.match_font('arial')
        # instantiate the Font class
        font = pg.font.Font(font_name, size)
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        text_rect.midtop = (x,y)
        self.screen.blit(text_surface, text_rect)
    #function to draw shop
    def draw_shop(self):
        panel_width = 500
        panel_height = 400
        panel = pg.Rect(
            (WIDTH - panel_width) // 2,
            (HEIGHT - panel_height) // 2,
            panel_width,
            panel_height
        )
        pg.draw.rect(self.screen, DARK_GRAY, panel)
        pg.draw.rect(self.screen, GOLD, panel, 4)

        self.draw_text("Gear Shop", 48, BLACK, WIDTH // 2, panel.top + 30)
        self.draw_text("Basic luck gear (200 coal, x1.5 luck)", 32, WHITE, WIDTH // 2, panel.top + 120)
        # self.draw_text("Advanced luck gear", 32, WHITE, WIDTH // 2, panel.top + 180)
        self.draw_text("Press escape to close", 24, LIGHT_GRAY, WIDTH // 2, panel.bottom -150)

    def draw(self):
        #draws differnt text on the screen
        self.screen.fill(BLUE)
        self.all_sprites.draw(self.screen)
        # self.draw_text("Frames per second: " + str(floor(1/self.dt) ), 24, WHITE, WIDTH/2, HEIGHT/4)
        self.draw_text("Press R to reset the mine and E to open gear shop", 20, WHITE, WIDTH/2, HEIGHT/4 + 30)
        total_blocks = sum(self.ore_counts.values())
        self.draw_text(f"Blocks: {total_blocks}", 24, WHITE, WIDTH // 2, HEIGHT/9)
        for index, (ore_type, count) in enumerate(self.ore_counts.items()):
            points = self.ore_points[ore_type]
            self.draw_text(
                f"{ore_type.title()}: {count}",
                20, WHITE, WIDTH/2, HEIGHT/9 + 30 * (index + 1)
            )
        if self.shop_open:
            self.draw_shop()
        pg.display.flip()

#game woahhhhh 
if __name__ == "__main__":
    g = Game()

while g.running:
    g.new()
    g.run()
#BOOM
pg.quit()