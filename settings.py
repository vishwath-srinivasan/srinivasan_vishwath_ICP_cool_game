import pygame as pg

WIDTH = 1600
HEIGHT = 900
TILESIZE = 32
TITLE = "Ballistic Basketball"
FPS = 30

#Colors in rgb format
BGCOLOR = (255, 100, 100)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLACK = (0, 0, 0)

#player settings
PLAYER_SPEED = 30
PLAYER_ACC = 2
PLAYER_GRAV = 4
PLAYER_FRIC = -0.12
PLAYER_HIT_RECT = pg.Rect(0, 0, TILESIZE-5, TILESIZE-5)
PLAYER_FRIC = -0.1
PLAYER_JUMP = 50

#hoop settings
HOOP_WIDTH_SCALE = 1.0
HOOP_HEIGHT_SCALE = 0.75 
HOOP_WIDTH = int(200 * HOOP_WIDTH_SCALE)
HOOP_HEIGHT = int(600 * HOOP_HEIGHT_SCALE)
HOOP_BACKBOARD = (44, 17, 20, 58)
HOOP_RIM = (76, 76)
HOOP_FRONT = (59, 73, 33, 10) #x, y, width, height of front part of rim
RED_HOOP = "left"
BLUE_HOOP = "right"

#player controls
RED_CONTROLS = {"left": pg.K_a, "right": pg.K_d, "jump": pg.K_w, "shoot": pg.K_f} #dictionary for player red controls
BLUE_CONTROLS = {"left": pg.K_LEFT, "right": pg.K_RIGHT, "jump": pg.K_UP, "shoot": pg.K_l} #dictionary for player blue controls
PLAYER_FEET_GAP = 5 #removes 5 pixels between shoes and floor

#ball settings
BALL_SIZE = 27
BALL_GRAV = 3
BALL_BOUNCE = 0.7
BALL_SHOT = (22,-36) #speed of ball in (x,y) when shot
BALL_AIR_DRAG = 0.99
BALL_MAX_SPEED = 55
BALL_PICKUP_DELAY = 500 #500 ms delay before picking up ball to make it fairer
BALL_ANCHORS = [(39, 55), (41, 60), (42, 63), (41, 60), (42, 63), (40, 54), (37, 9), (39, 39)] #positions of ball to anchor onto player when someone has possession

#backboard settings
BACKBOARD_BOUNCE = 0.65 #how much speed ball keeps after bouncing off
BACKBOARD_GRIP = 0.9 #speed kept when ball is sliding off of backboard

#scoring settings
HOOP_SCORE_HALF = 14 #pixels distance of how far ball has to be from rim to score
THREE_POINT_DISTANCE = 300 #pixel distance from hoop from 3 point line

#shooting bar settings
SHOT_METER_TIME = 700
SHOT_GREEN_CENTER = 0.82
SHOT_GREEN_WIDTH_2 = 0.17
SHOT_GREEN_WIDTH_3 = 0.115
SHOT_CONTEST_MULT = 0.6
CONTEST_DISTANCE = 110
SHOT_MISS_BASE = 0.04
SHOT_MISS_SCALE = 1.4
SHOT_JITTER = 0.01
SHOT_FEEDBACK_TIME = 1000
METER_WIDTH = 90
METER_HEIGHT = 12
YELLOW = (255, 220, 0)
DARK_GRAY = (40, 40, 40)
METER_GREEN = (40, 220, 80)

#blocking settings
BLOCK_KNOCK_X = 14 #how fast the ball gets swatted sideways when blocked
BLOCK_KNOCK_Y = -12 #how fast the ball pops up when blocked
BLOCK_TEXT_TIME = 1000 #ms the "BLOCKED!" text stays on screen

#shot clock settings
SHOT_CLOCK_TIME = 12000 #ms you have to shoot after getting the ball (12 seconds)
SHOT_CLOCK_WARNING = 5000 #countdown shows on screen during the last 5 seconds
VIOLATION_TEXT_TIME = 1500 #ms the "SHOT CLOCK VIOLATION" text stays on screen

#powerup settings
POWERUP_SIZE = 32
POWERUP_GRAV = 0.5
POWERUP_MAX_SPEED = 8
POWERUP_MIN_SPAWN = 5000
POWERUP_MAX_SPAWN = 9000
POWERUP_DURATION = 5000
POWERUP_HEIGHT_MULT = 1.5
POWERUP_SPEED_MULT = 1.75
POWERUP_TYPES = ["height", "speed"]