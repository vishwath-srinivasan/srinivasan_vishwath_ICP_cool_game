#This file was created by: Vishwath Srinivasan
#Code inspired by Chris Bradfield who was inspired by Notch

'''
Why are we making game a class?
Why is it capitalized?
What is init?
What is pass?

Game Name: Ballistic Basketball

Design Goals: basketball game that can shoot with user input, graphic output, and follows regular basketball rules to a certain extent
Goal of Game: Score more points than your opponents while utilizing powerups to your advantage
Rules: Stay within boundaries, you can only use powerups if you have it, regular basketball rules, no harrasing opponents
Feedback: When you score a basket, particles will come and score will update. When you click keys, player's position will adjust accordingly to the assigned input
Freedom: You can score however you want as long as you comply with the rules of Ballistic Basketball
'''

import pygame as pg #importing as pg to make typing pygame easier
from os import path
from settings import * #imports everything from settings.py
from sprites import * #imports everything from sprites.py
from utils import *
from math import floor, ceil
from random import randint

class Game: #initializing class Game
    def __init__(self):
        pg.init() #initializing pygame
        pg.mixer.init() #initializing pygame sound
        self.screen = pg.display.set_mode((WIDTH, HEIGHT), pg.FULLSCREEN | pg.SCALED) #full screen and scaled 1600x900 screen to fit on any computer screen
        print("game initialized...")
        pg.display.set_caption(TITLE) #changing window name to TITLE from settings.py
        self.running = True
        self.playing = True
        self.clock = pg.time.Clock()
        self.score = 0
    def load_data(self, map):
        self.game_dir = path.dirname(__file__)
        self.game_save_file = path.join(self.game_dir, "highscore.txt")
        self.img_dir = path.join(self.game_dir, 'images')
        self.snd_dir = path.join(self.game_dir, 'audio') #gets directory from folder for audio and images
        self.pickup_snd = pg.mixer.Sound(path.join(self.snd_dir, "coin.mp3")) #gets sound file from audio folder for coin collecting sound 
        self.jump_snd = pg.mixer.Sound(path.join(self.snd_dir, "Jump33.wav")) #gets jump sound file from audio folder for when user jumps
        self.map = Map(path.join(self.game_dir, map)) #loads map data

        try:
            with open(self.game_save_file, "x", encoding="utf-8") as file:
                file.write("hello world")
        except FileExistsError:
            print("File already exists")

        with open(self.game_save_file, 'r') as file:
            try:
                self.high_score = int(file.read())
            except:
                self.high_score = 0
                print("high score set to zero")
    def new(self):
        self.load_data('map.txt') #loads the map format from map.txt
        self.all_sprites = pg.sprite.Group()
        self.all_walls = pg.sprite.Group()
        self.all_hoops = pg.sprite.Group()
        self.all_coins = pg.sprite.Group() #loads all the groups for all the types of objects
        self.all_particles = pg.sprite.Group()
        self.all_players = pg.sprite.Group()
        self.all_powerups = pg.sprite.Group()

        for row, tiles in enumerate(self.map.data): #uses enumeration to iterate through each letter to put respective thing on map
            for col, tile in enumerate(tiles):
                if tile == "1":
                    Wall(self, col, row)
                if tile == "H":
                    Hoop(self, col, row)
                    Wall(self, col, row) #to prevent hoop from falling underground
                #if tile == "C":
                    #Coin(self, col, row)
        for row, tiles in enumerate(self.map.data): #saves Player for last, so it loads properly
            for col, tile in enumerate(tiles):
                if tile == "P":
                    self.player1 = Player(self, col, row, "player1_spritesheet.png", RED_CONTROLS)
                if tile == "B":
                    self.player2 = Player(self, col, row, "player2_spritesheet.png", BLUE_CONTROLS)
        self.next_powerup = pg.time.get_ticks() + randint(POWERUP_MIN_SPAWN, POWERUP_MAX_SPAWN) #chooses a random spawning time for powerups to fall
        self.player1.hoop_side = RED_HOOP
        self.player2.hoop_side = BLUE_HOOP
        self.player1.opponent = self.player2
        self.player2.opponent = self.player1
        self.ball = Ball(self, self.player1) #red player starts with the ball
        self.shot_clock_on = True #shot clock only runs while someone is holding the ball
        self.shot_clock_end = pg.time.get_ticks() + SHOT_CLOCK_TIME
        self.violation_end = 0 #time when "SHOT CLOCK VIOLATION" text disappears
    def spawn_powerup(self):
        now = pg.time.get_ticks()
        if now >= self.next_powerup:
            if len(self.all_powerups) == 0: #only allows 1 uncollected powerup at a time
                map_width = min(WIDTH, len(self.map.data[0]) * TILESIZE) #determines usable map width for falling positions
                x = randint(TILESIZE * 2, map_width - TILESIZE * 2) #generates random x position
                powerup_type = POWERUP_TYPES[randint(0, len(POWERUP_TYPES) - 1)] #randomly selects powerup type
                Powerup(self, x, TILESIZE, powerup_type) #spawns powerup at top of screen
            self.next_powerup = now + randint(POWERUP_MIN_SPAWN, POWERUP_MAX_SPAWN) #chooses next powerup time
    def run(self):
        self.playing = True
        while self.playing: #will always be True until user exits game where self.running will become False
            self.dt = self.clock.tick(FPS) / 1000
            self.events() #when user launches game, self.running will be True, so it will run the events method
            self.draw() #draws the background color
            self.update() #updates the movement of the white block
    def events(self):
        for event in pg.event.get():
            quit_pressed = event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE #full screen has no X button, so quit key is escape key
            if event.type == pg.QUIT or quit_pressed:
                if self.score > self.high_score: #checks if current game score is higher than the high_score. if it is, it will overwrite the high score. otherwise, it will stay the same.
                    with open(path.join(self.game_dir, self.game_save_file), 'w') as f:
                        f.write(str(self.score))
                if self.playing:
                    self.playing = False
                self.running = False
            if event.type == pg.KEYDOWN:
                for player in self.all_players:
                    if event.key == player.controls["shoot"]:
                        player.shoot() #starts filling the shot meter
            if event.type == pg.KEYUP:
                for player in self.all_players:
                    if event.key == player.controls["shoot"]:
                        player.release_shot() #letting go of the key shoots the ball
    def draw_text(self, text, size, color, x, y): #sets our text size, font, and everything, so we can put text
        font_name = pg.font.match_font('arial')
        font = pg.font.Font(font_name, size)
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        text_rect.midtop = (x,y)
        self.screen.blit(text_surface, text_rect) #puts it on screen
    def show_start_screen(self): #instructions screen that shows before the game starts
        lines = [
        ("BALLISTIC BASKETBALL", 64, YELLOW),
        ("", 10, WHITE),
        ("GOAL", 30, YELLOW),
        ("Score more points than your opponent. Red shoots on the RED hoop, Blue shoots on the BLUE hoop.", 22, WHITE),
        ("Scoring on the wrong hoop gives the points to your opponent. Shots from far away are worth 3.", 22, WHITE),
        ("", 10, WHITE),
        ("CONTROLS", 30, YELLOW),
        ("Red:  A / D to move,  W to jump,  F to shoot", 22, WHITE),
        ("Blue:  Left / Right arrows to move,  Up arrow to jump,  L to shoot", 22, WHITE),
        ("", 10, WHITE),
        ("SHOOTING", 30, YELLOW),
        ("Hold your shoot key to fill the meter, then let go when the needle is in the GREEN zone.", 22, WHITE),
        ("Too early and the shot comes up short. Too late and it flies long. You can't move while shooting.", 22, WHITE),
        ("The green zone is smaller on 3 pointers and when your opponent is guarding you.", 22, WHITE),
        ("", 10, WHITE),
        ("DEFENSE", 30, YELLOW),
        ("Stand close to the shooter to make their shot harder.", 22, WHITE),
        ("Jump into the ball while it's still going up to BLOCK the shot.", 22, WHITE),
        ("Touch a loose ball to pick it up.", 22, WHITE),
        ("", 10, WHITE),
        ("SHOT CLOCK AND POWERUPS", 30, YELLOW),
        ("You have " + str(SHOT_CLOCK_TIME // 1000) + " seconds to shoot or the ball goes to your opponent.", 22, WHITE),
        ("Grab falling powerups for super jump or super speed for " + str(POWERUP_DURATION // 1000) + " seconds.", 22, WHITE),
        ("", 20, WHITE),
        ("Press ENTER to start          Press ESC to quit", 30, YELLOW),
    ]
        waiting = True
        while waiting:
            self.clock.tick(FPS)
            self.screen.fill(BGCOLOR)
            y = 40
            for text, size, color in lines: #draws each line under the last one
                if text != "":
                    self.draw_text(text, size, color, WIDTH/2, y)
                y += size + 8
            pg.display.flip()
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    waiting = False
                    self.running = False
                if event.type == pg.KEYDOWN:
                    if event.key == pg.K_ESCAPE: #quits from the instructions screen
                        waiting = False
                        self.running = False
                    if event.key == pg.K_RETURN: #starts the game
                        waiting = False
    def draw(self):
        self.screen.fill(BGCOLOR) #tells the code which color to fill the background
        self.all_sprites.draw(self.screen) #everything will be drawn on the screen
        for hoop in self.all_hoops:
            self.screen.blit(hoop.front, hoop.front_pos) #drawing 3 point line
            if hoop.side == self.player1.hoop_side: #labels whose hoop it is
                owner = "RED"
            else:
                owner = "BLUE"
            self.draw_text(owner, 20, WHITE, hoop.rim.x, hoop.backboard.top - 26)
        for player in self.all_players:
            player.draw_meter(self.screen) #draws shot meter above player's head while shooting
            if pg.time.get_ticks() < player.block_text_end:
                self.draw_text("BLOCKED!", 24, YELLOW, player.rect.centerx, player.rect.top - 60)
        now = pg.time.get_ticks()
        time_left = self.shot_clock_end - now
        if self.shot_clock_on and time_left <= SHOT_CLOCK_WARNING: #countdown during last 5 seconds
            self.draw_text(str(ceil(time_left / 1000)), 48, WHITE, WIDTH/2, HEIGHT/6 - 20)
        if now < self.violation_end:
            self.draw_text("SHOT CLOCK VIOLATION", 36, YELLOW, WIDTH/2, HEIGHT/3)
        self.draw_text("FPS: " + str(floor(1/self.dt)), 24, WHITE, WIDTH/2, HEIGHT/4) #FPS on screen
        self.draw_text("Red: " + str(self.player1.points), 24, WHITE, WIDTH/2 - 150, HEIGHT/6)
        self.draw_text("Blue: " + str(self.player2.points), 24, WHITE, WIDTH/2 + 150, HEIGHT/6) #player scores
        pg.display.flip() #shows everything that was just drawn
    #AI helped me code this method. If a player holds the ball for more than 12 seconds without shooting, the ball goes to the other player.
    #I learned how to use a saved end time to make a countdown timer in pygame.
    def check_shot_clock(self):
        if self.shot_clock_on and self.ball.owner and pg.time.get_ticks() >= self.shot_clock_end:
            holder = self.ball.owner
            holder.charging = False #cancels a shot that was being charged
            self.ball.give_to(holder.opponent) #other player gets the ball
            self.violation_end = pg.time.get_ticks() + VIOLATION_TEXT_TIME
    def update(self):
        self.check_shot_clock() #gives ball to other player if shot clock runs out
        self.all_sprites.update() #updates the position of all sprites
        self.spawn_powerup() #checks if new powerup should spawn
if __name__ == "__main__": #checks if we are in main.py and if we are in main.py, it will initialize Game
    g = Game()
g.show_start_screen() #shows the instructions before the game starts
while g.running: #keeps the window open forever
    g.new()
    g.run()