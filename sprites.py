import pygame as pg #imports pygame with shorthand of pg
from settings import * #imports everything from settings.py
from pygame.sprite import Sprite #imports Sprite class
from os import path #imports path to let us use our system's directory system
from utils import *
from math import sqrt
from random import randint

vec = pg.math.Vector2

#used AI to help wtih shooting and defense mechanism

def collide_hit_rect(one, two):
    return one.hit_rect.colliderect(two.rect)

def collide_with_walls(sprite, group, dir): #wall collision by checking hitbox of Player vs Wall so it doesn't faze through
    #check for x collision
    if dir == 'x':
        #checking to see if we've collided with hitrects
        hits = pg.sprite.spritecollide(sprite, group, False, collide_hit_rect)
        if hits: 
            if hits[0].rect.centerx > sprite.hit_rect.centerx: #checks if we're to the left of the wall/object
                sprite.pos.x = hits[0].rect.left - sprite.hit_rect.width / 2 #reposition the player (sprite) to left side of wall/object
            if hits[0].rect.centerx < sprite.hit_rect.centerx: #checks if we're to the right of the wall/object
                sprite.pos.x = hits[0].rect.right + sprite.hit_rect.width / 2 #reposition player (sprite) to right side of wall/object
            sprite.vel.x = 0
            sprite.hit_rect.centerx = sprite.pos.x
    if dir == 'y':
        hits = pg.sprite.spritecollide(sprite, group, False, collide_hit_rect)
        if hits:
            if hits[0].rect.centery > sprite.hit_rect.centery: #checks if we're above wall/object
                sprite.pos.y = hits[0].rect.top - sprite.hit_rect.height / 2 #reposition player (sprite) to upper side of wall
            if hits[0].rect.centery < sprite.hit_rect.centery: #checks if we're below wall/object
                sprite.pos.y = hits[0].rect.bottom + sprite.hit_rect.height / 2 #reposition player (sprite) to lower side of wall
            sprite.vel.y = 0
            sprite.hit_rect.centery = sprite.pos.y

class Player(Sprite): #creates class Player
    def __init__(self, game, x, y, sheet, controls): #method that initializes Sprite, only runs once
        self.groups = game.all_sprites, game.all_players #gets all of the sprite images
        Sprite.__init__(self, self.groups) #initializes Sprite
        self.game = game
        self.controls = controls
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, sheet))
        self.load_images()
        self.image = self.frames_r[0] #first frame for right direction
        self.rect = self.image.get_rect()
        self.hit_rect = PLAYER_HIT_RECT.copy() #copying hitbox for 2nd player
        self.vel = vec(0,0)
        self.acc = vec(0,0)
        self.pos = vec(x*TILESIZE,y*TILESIZE)
        self.hit_rect.center = (self.pos.x, self.pos.y)
        self.rect.centerx = self.hit_rect.centerx
        self.rect.bottom = self.hit_rect.bottom + PLAYER_FEET_GAP
        self.jumping = False
        self.jump_time = 0
        self.facing_left = False
        self.ball_anchor = BALL_ANCHORS[0]
        self.last_update = 0
        self.current_frame = 0
        self.coins = 0
        self.points = 0
        self.cofric = -0.1
        self.height_end = 0 #time when height powerup expires
        self.speed_end = 0 #time when speed powerup expires
        self.jump_pressed = False #jump key was pressed or not
        self.charging = False #true while shoot key is held down
        self.meter_start = 0 #time the shoot key was pressed
        self.meter_value = 0 #how full the meter is (0 to 1)
        self.green_width = SHOT_GREEN_WIDTH_2 #size of current green zone
        self.contested = False #true if opponent is close when shooting
        self.feedback_text = "" #result text shown after shooting
        self.feedback_color = WHITE
        self.feedback_end = 0 #time when result text disappears
        self.block_text_end = 0 #time when "BLOCKED!" text disappears
    def load_images(self): #gets all frames to animate from for sprite
        self.frames_r = [self.spritesheet.get_image(0, 0, 50, 150), #idle
                         self.spritesheet.get_image(50, 0, 50, 150), #run 1
                         self.spritesheet.get_image(100, 0, 50, 150), #run 2
                         self.spritesheet.get_image(150, 0, 50, 150), #run 3
                         self.spritesheet.get_image(200, 0, 50, 150), #run 4
                         self.spritesheet.get_image(250, 0, 50, 150), #jump: takeoff
                         self.spritesheet.get_image(300, 0, 50, 150), #jump: rising
                         self.spritesheet.get_image(350, 0, 50, 150)] #jump: falling
        self.frames_l = [pg.transform.flip(self.frames_r[0], True, False), #mirrored copies for facing left
                         pg.transform.flip(self.frames_r[1], True, False),
                         pg.transform.flip(self.frames_r[2], True, False),
                         pg.transform.flip(self.frames_r[3], True, False),
                         pg.transform.flip(self.frames_r[4], True, False),
                         pg.transform.flip(self.frames_r[5], True, False),
                         pg.transform.flip(self.frames_r[6], True, False),
                         pg.transform.flip(self.frames_r[7], True, False)]
    def get_keys(self): #gets input to move Player
        # self.vel = vec(0,0)
        keys = pg.key.get_pressed()
        now = pg.time.get_ticks()
        jump_pressed = keys[self.controls["jump"]] #checks if jump key is currently pressed
        acceleration = PLAYER_ACC #sets acceleration to default player acceleration
        if now < self.speed_end: #checks if speed powerup is active
            acceleration *= POWERUP_SPEED_MULT
        if not self.charging: #feet are set whle shooting, so you can't run during your shot
            if keys[self.controls["left"]]:
                self.acc.x = -acceleration
                self.facing_left = True
            if keys[self.controls["right"]]:
                self.acc.x = acceleration
                self.facing_left = False
        if jump_pressed and not self.jump_pressed: #only jumps when key is pressed once
            self.jump()
        self.jump_pressed = jump_pressed #stores key state for next frame
    def on_ground(self): #checks if player is on the ground for jumping
        self.hit_rect.y += 2 #goes down 2 pixels
        hits = pg.sprite.spritecollide(self, self.game.all_walls, False, collide_hit_rect) #checks if there's collision
        self.hit_rect.y -= 2 #goes back up
        return bool(hits) #returns True/False for collision to determine if player is on ground or not
    def jump(self):
        #only allows jumping if player is on the ground and not currently jumping
        if self.on_ground() and not self.jumping and self.vel.y >= 0:
            self.jumping = True
            self.jump_time = pg.time.get_ticks() #starts tracking jump time
            jump_height = PLAYER_JUMP #sets default jumping velocity
            if self.jump_time < self.height_end: #checks if hieght powerup is active
                jump_height *= POWERUP_HEIGHT_MULT #increases jumping velocity
            self.vel.y = -jump_height #applies change in jumping velocity
    def is_jumping(self):
        if self.vel.y >= 0 and self.on_ground(): 
            self.jumping = False #if going back down, Player is not jumping --> jumping = False
    #AI helped me code this method. It finds which hoop the player is shooting at by picking the closest hoop in the direction they are facing.
    #I learned how to loop through a group of sprites and keep track of the closest one using abs() for distance.
    def target_hoop(self): #the hoop this player is shooting at (closest one they are facing)
        if self.facing_left:
            direction = -1
        else:
            direction = 1
        target = None
        closest = None
        for hoop in self.game.all_hoops:
            dx = hoop.rim.x - self.hit_rect.centerx
            if closest is None or abs(dx) < abs(closest.rim.x - self.hit_rect.centerx):
                closest = hoop
            if dx * direction >= 0 and (target is None or abs(dx) < abs(target.rim.x - self.hit_rect.centerx)):
                target = hoop
        if target is None: #no hoop in front, so aim at the closest one
            return closest
        return target
    #AI helped me code this method. It sets how big the green zone on the shot meter is, making it smaller for 3 pointers and when the opponent is close.
    #I learned how to compare the positions of two sprites to check if one is guarding the other.
    def update_green_zone(self): #green zone gets smaller for 3s and when guarded
        hoop = self.target_hoop()
        if hoop and abs(self.hit_rect.centerx - hoop.rim.x) >= THREE_POINT_DISTANCE:
            width = SHOT_GREEN_WIDTH_3
        else:
            width = SHOT_GREEN_WIDTH_2
        opp = self.opponent
        self.contested = abs(opp.hit_rect.centerx - self.hit_rect.centerx) < CONTEST_DISTANCE and abs(opp.hit_rect.centery - self.hit_rect.centery) < CONTEST_DISTANCE
        if self.contested:
            width *= SHOT_CONTEST_MULT
        self.green_width = width
    #AI helped me code this method. When the shoot key is pressed, it starts filling the shot meter instead of shooting right away.
    #I learned how to use pg.time.get_ticks() to remember when something started so I can measure how long a key is held.
    def shoot(self): #shoot key pressed: start filling the shot meter
        if self.game.ball.owner is self and not self.charging: #if you're shooting, it will check if you have the ball or not
            self.charging = True
            self.meter_start = pg.time.get_ticks()
            self.meter_value = 0
            self.feedback_end = 0
            self.update_green_zone()
    #AI helped me code this method. When the shoot key is let go, it checks how close the release was to the green zone and changes the shot's power (early = short, late = long).
    #I learned how to turn timing into a number that changes the game's physics, and why changing power works better than changing aim (long shots kept banking in off the backboard).
    def release_shot(self): #shoot key released: shot power depends on timing
        if not self.charging:
            return
        self.charging = False
        if self.game.ball.owner is not self:
            return
        self.update_green_zone()
        error = self.meter_value - SHOT_GREEN_CENTER #negative = early, positive = late
        half = self.green_width / 2
        if abs(error) <= half: #released in the green = perfect shot
            power = 1
            self.feedback_text = "PERFECT!"
            self.feedback_color = METER_GREEN
        else:
            if error > 0:
                sign = 1
            else:
                sign = -1
            beyond = abs(error) - half #how far outside the green zone the release was
            #early shots come up short, late shots fly long
            power = 1 + sign * (SHOT_MISS_BASE + beyond * SHOT_MISS_SCALE) + randint(-100, 100) / 100 * SHOT_JITTER
            power = max(0.45, min(1.5, power)) #keeps really bad shots as airballs instead of throwing backwards
            if sign > 0:
                timing = "LATE"
            else:
                timing = "EARLY"
            if beyond < 0.04:
                self.feedback_text = "SLIGHTLY " + timing
                self.feedback_color = YELLOW
            else:
                if beyond > 0.2:
                    self.feedback_text = "VERY " + timing
                else:
                    self.feedback_text = timing
                self.feedback_color = RED
        if self.contested:
            self.feedback_text += " (CONTESTED)"
        self.feedback_end = pg.time.get_ticks() + SHOT_FEEDBACK_TIME
        self.game.ball.shoot(power) #shoots ball
    def animate(self):
        now = pg.time.get_ticks()
        if now - self.last_update > 100: #checks if time between last update is greater than 350 ms
            self.last_update = now
            self.current_frame = (self.current_frame + 1) % 4 #updates to next frame then when at last frame for correct player modulus remainder will set it back to 0
        if not self.on_ground(): #if not on the ground
            if self.jumping and now - self.jump_time < 100: #if jumping and time ellapsed is less than 100 ms
                frame = 5
            elif self.vel.y < 0: #if going back down
                frame = 6
            else:
                frame = 7
        elif abs(self.vel.x) > 1: #if on the ground and moving
            frame = 1 + self.current_frame
        else:
            frame = 0
        if self.facing_left: #check if facing left
            frames = self.frames_l
        else:
            frames = self.frames_r
        self.image = frames[frame] #setting new frame
        bx, by = BALL_ANCHORS[frame]
        if self.facing_left:
            self.ball_anchor = (49 - bx, by) #moves ball on the other side (moving across x axis)
        else:
            self.ball_anchor = (bx, by) #sets ball_anchor to the appropriate position based on the player's frame
    def get_powerup(self, powerup_type):
        now = pg.time.get_ticks() #gets current time
        #sets experiation time for collected powerup
        if powerup_type == "height":
            self.height_end = now + POWERUP_DURATION
        elif powerup_type == "speed":
            self.speed_end = now + POWERUP_DURATION
    #AI helped me code this method. It fills the shot meter every frame based on how long the key has been held, and shoots automatically if the meter fills all the way.
    #I learned how to turn time passed into a value from 0 to 1 and use min() so it never goes past full.
    def update_meter(self):
        if self.charging:
            if self.game.ball.owner is not self: #cancels meter if ball is lost
                self.charging = False
                return
            self.meter_value = min(1, (pg.time.get_ticks() - self.meter_start) / SHOT_METER_TIME)
            self.update_green_zone()
            if self.meter_value >= 1: #held too long, ball is forced out (very late)
                self.release_shot()
    #AI helped me code this method. It draws the horizontal shot meter above the player's head, with the green zone, the needle, and the result text after the shot.
    #I learned how to draw shapes with pg.draw.rect and how to make a see-through surface with pg.SRCALPHA.
    def draw_meter(self, screen): #draws horizontal shot meter above player's head
        now = pg.time.get_ticks()
        if not self.charging and now >= self.feedback_end:
            return
        x = self.rect.centerx - METER_WIDTH // 2
        y = self.rect.top - 30
        pg.draw.rect(screen, DARK_GRAY, (x, y, METER_WIDTH, METER_HEIGHT)) #background of meter
        green_left = x + (SHOT_GREEN_CENTER - self.green_width / 2) * METER_WIDTH
        pg.draw.rect(screen, METER_GREEN, (round(green_left), y, max(2, round(self.green_width * METER_WIDTH)), METER_HEIGHT)) #green zone
        fill = round(self.meter_value * METER_WIDTH)
        if self.charging:
            fill_surface = pg.Surface((max(1, fill), METER_HEIGHT), pg.SRCALPHA)
            fill_surface.fill((255, 255, 255, 110)) #see-through fill so the green zone still shows
            screen.blit(fill_surface, (x, y))
        pg.draw.rect(screen, WHITE, (x + fill - 2, y - 3, 4, METER_HEIGHT + 6)) #needle showing current/release point
        pg.draw.rect(screen, WHITE, (x - 1, y - 1, METER_WIDTH + 2, METER_HEIGHT + 2), 1) #outline
        if not self.charging and self.feedback_text:
            self.game.draw_text(self.feedback_text, 16, self.feedback_color, self.rect.centerx, y - 20)
    def update(self):
        self.animate()
        self.update_meter()
        self.is_jumping()
        self.acc = vec(0,PLAYER_GRAV)
        self.get_keys() #waits for input from games
        self.acc.x += self.vel.x * PLAYER_FRIC
        self.acc.y += self.vel.y * PLAYER_FRIC
        self.vel += self.acc
        if abs(self.vel.x) < 0.1:
            self.vel.x = 0
        if abs(self.vel.y) < 0.1:
            self.vel.y = 0
        dx = self.vel.x + 0.5 * self.acc.x #splits horizontal movement into smaller steps to prevent clipping
        dy = self.vel.y + 0.5 * self.acc.y #splits vertical movement into smaller steps to prevent clipping
        x_steps = int(abs(dx) / 8) + 1
        for i in range(x_steps):
            self.pos.x += dx / x_steps
            self.hit_rect.centerx = round(self.pos.x)
            hits = pg.sprite.spritecollide(self, self.game.all_walls, False, collide_hit_rect)
            if hits:
                if dx > 0:
                    for hit in hits: #handles collision when falling
                        self.hit_rect.right = min(self.hit_rect.right, hit.rect.left)
                elif dx < 0:
                    for hit in hits: #handles collision when jumping upward
                        self.hit_rect.left = max(self.hit_rect.left, hit.rect.right)
                #updates position and stops vertical movement
                self.pos.x = self.hit_rect.centerx
                self.vel.x = 0
                break
        y_steps = int(abs(dy) / 8) + 1
        for i in range(y_steps):
            self.pos.y += dy / y_steps
            self.hit_rect.centery = round(self.pos.y)
            hits = pg.sprite.spritecollide(self, self.game.all_walls, False, collide_hit_rect)
            if hits:
                if dy > 0:
                    #lands the player above the floor
                    for hit in hits:
                        self.hit_rect.bottom = min(self.hit_rect.bottom, hit.rect.top)
                    self.jumping = False
                elif dy < 0:
                    #prevents the player from clipping through the ceiling
                    for hit in hits:
                        self.hit_rect.top = max(self.hit_rect.top, hit.rect.bottom)
                self.pos.y = self.hit_rect.centery
                self.vel.y = 0
                break
        #synchronizes player's sprite with hitbox
        self.rect.centerx = self.hit_rect.centerx
        self.rect.bottom = self.hit_rect.bottom + PLAYER_FEET_GAP #moves player down 5 pixels

class Ball(Sprite):
    def __init__(self, game, owner):
        self.groups = game.all_sprites
        Sprite.__init__(self, self.groups)  
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "ball.png"))
        self.image = self.spritesheet.get_image(0, 0, 18, 18)
        self.image = pg.transform.scale(self.image, (BALL_SIZE, BALL_SIZE)) #changing the scale of the image to make the ball bigger
        self.rect = self.image.get_rect()
        self.pos = vec(0,0)
        self.vel = vec(0,0) 
        self.owner = owner
        self.release_time = 0
        self.follow_owner()
        self.shooter = None
        self.shot_x = 0
    def follow_owner(self): #ball stays attached to player
        bx, by = self.owner.ball_anchor
        self.rect.center = (self.owner.rect.left + bx, self.owner.rect.top + by)
        self.pos = vec(self.rect.center)
    #AI helped me code this method. It gives the ball to a player and restarts the 12 second shot clock.
    #I learned that putting repeated code into one method means I only have to change it in one place.
    def give_to(self, player): #gives the ball to a player and restarts the shot clock
        self.owner = player
        self.shooter = None
        self.vel = vec(0,0)
        self.game.shot_clock_on = True
        self.game.shot_clock_end = pg.time.get_ticks() + SHOT_CLOCK_TIME
    def shoot(self, power = 1):
        #power comes from shot meter: 1 = perfect, below 1 = short (early), above 1 = long (late)
        self.follow_owner()
        if self.owner.facing_left:
            direction = -1
        else:
            direction = 1

        target = None
        closest = None
        target_distance = float("inf")
        closest_distance = float("inf")

        #finding closest hoop in direction player is facing
        for hoop in self.game.all_hoops:
            dx = hoop.rim.x - self.owner.hit_rect.centerx
            distance = abs(dx)
            if distance < closest_distance:
                closest = hoop
                closest_distance = distance
            if dx * direction >= 0 and distance < target_distance:
                target = hoop
                target_distance = distance
        #aiming at nearest hoop if neither hoop is in front
        if target is None:
            target = closest
        if target is None:
            self.vel = vec(direction * BALL_SHOT[0], BALL_SHOT[1])
        else:
            dx = target.rim.x - self.pos.x
            dy = target.rim.y - self.pos.y
            #longer shots have higher arcs
            clearance = min(145, 40 + abs(dx) * 0.16)
            apex_y = min(self.pos.y, target.rim.y) - clearance
            #prevents shot from hitting top of map
            apex_y = max(TILESIZE + BALL_SIZE / 2 + 4, apex_y)
            #calculates how long ball rises and falls
            rise_time = sqrt(2 * max(0, self.pos.y - apex_y) / BALL_GRAV)
            fall_time = sqrt(2 * max(0, target.rim.y - apex_y) / BALL_GRAV)
            frames = max(1, round(rise_time + fall_time))
            #calculates velocities while accounting for gravity and air resistance
            drag_sum = BALL_AIR_DRAG * (1 - BALL_AIR_DRAG ** frames) / (1 - BALL_AIR_DRAG)
            vx = dx / drag_sum
            vy = dy / frames - BALL_GRAV * (frames + 1) / 2
            self.vel = vec(vx, vy)
        self.vel *= power #bad timing changes how hard the ball is thrown
        self.shooter = self.owner
        self.shot_x = self.owner.hit_rect.centerx
        self.owner = None
        self.release_time = pg.time.get_ticks()
        self.game.shot_clock_on = False #shot clock stops once the shot is up
    #AI helped me code this method. If the defender is in the air and touches the ball while it is still going up, the shot is blocked and the ball gets knocked back.
    #I learned how to use colliderect for collisions and how checking velocity (going up vs down) can be used for game rules like goaltending.
    def check_block(self):
        if self.shooter is None: #only shots can be blocked
            return
        if self.vel.y >= 0: #can only block the ball on the way up (no goaltending)
            return
        defender = self.shooter.opponent
        if defender.on_ground(): #defender has to jump to block
            return
        if defender.rect.inflate(-14, 0).colliderect(self.rect):
            #swats the ball back the way it came
            if self.vel.x > 0:
                self.vel.x = -BLOCK_KNOCK_X
            else:
                self.vel.x = BLOCK_KNOCK_X
            self.vel.y = BLOCK_KNOCK_Y
            self.shooter = None #blocked shot can't score
            self.release_time = pg.time.get_ticks() #nobody can grab it right away
            defender.block_text_end = pg.time.get_ticks() + BLOCK_TEXT_TIME
    def hit_backboard(self):
        for hoop in self.game.all_hoops:
            board = hoop.backboard #creates a hitbox for every backboard of every hoop
            if self.rect.colliderect(board):
                #how far ball has sunk into each direction of the board
                from_left = self.rect.right - board.left
                from_right = board.right - self.rect.left
                from_top = self.rect.bottom - board.top
                from_bottom = board.bottom - self.rect.top
                shallowest = min(from_left, from_right, from_top, from_bottom)
                if shallowest == from_left:
                    self.rect.right = board.left
                    if self.vel.x > 0: #if moving right into the board
                        self.vel.x *= -BACKBOARD_BOUNCE #change direction
                    self.vel.y *= BACKBOARD_GRIP
                elif shallowest == from_right:
                    self.rect.left = board.right
                    if self.vel.x < 0: #if moving left into the board
                        self.vel.x *= -BACKBOARD_BOUNCE #change direction
                    self.vel.y *= BACKBOARD_GRIP
                elif shallowest == from_top:
                    self.rect.bottom = board.top
                    if self.vel.y > 0: #if moving down into the board
                        self.vel.y *= -BACKBOARD_BOUNCE
                    self.vel.x *= BACKBOARD_GRIP
                else:
                    self.rect.top = board.bottom
                    if self.vel.y < 0: #if moving up into the board
                        self.vel.y *= -BACKBOARD_BOUNCE
                    self.vel.x *= BACKBOARD_GRIP
                self.pos = vec(self.rect.center) #avoids rect confusion within the game, so nothing gets affected
    def check_score(self, old_x, old_y):
        if self.shooter is None:
            return
        for hoop in self.game.all_hoops:
            crossed = old_y < hoop.rim.y and self.rect.centery >= hoop.rim.y #checks if ball went from above rim line to below it
            if crossed and self.rect.centery > old_y:
                distance = (hoop.rim.y - old_y) / (self.rect.centery - old_y)
                cross_x = old_x + (self.rect.centerx - old_x) * distance
                if abs(cross_x - hoop.rim.x) <= hoop.score_range:
                    if abs(self.shot_x - hoop.rim.x) >= THREE_POINT_DISTANCE:
                        points = 3
                    else:
                        points = 2
                    if hoop.side == self.shooter.hoop_side: #if scored on their designated hoop
                        scorer = self.shooter
                    else: #scored on opponent's hoop
                        scorer = self.shooter.opponent
                    scorer.points += points
                    self.shooter = None
                    self.rect.center = (cross_x, hoop.rim.y)
                    self.pos = vec(self.rect.center)
                    self.vel.x *= 0.2
                    self.vel.y *= 0.6
    def update(self):
        if self.owner: #if it's anchored
            self.follow_owner()
            return
        old_x = self.rect.centerx
        old_y = self.rect.centery
        self.vel.y = min(self.vel.y + BALL_GRAV, BALL_MAX_SPEED)
        self.vel.x *= BALL_AIR_DRAG
        self.pos.x += self.vel.x
        self.rect.centerx = self.pos.x
        hit = pg.sprite.spritecollideany(self, self.game.all_walls)
        if hit:
            if self.vel.x > 0:
                self.rect.right = hit.rect.left
            else:
                self.rect.left = hit.rect.right
            self.pos.x = self.rect.centerx
            self.vel.x *= -BALL_BOUNCE
        self.pos.y += self.vel.y
        self.rect.centery = self.pos.y
        hit = pg.sprite.spritecollideany(self, self.game.all_walls)
        if hit:
            if self.vel.y > 0:
                self.rect.bottom = hit.rect.top
            else:
                self.rect.top = hit.rect.bottom
            self.pos.y = self.rect.centery
            self.vel.y *= -BALL_BOUNCE
            if abs(self.vel.y) < 6: #if y velocity is too small to bounce, it will stop bouncing
                self.vel.y = 0
                self.vel.x *= 0.8
        self.hit_backboard() #bounces off backboard if in contact
        self.check_block() #checks if the defender blocked the shot
        self.check_score(old_x, old_y) #checks if ball dropped through the rim
        if pg.time.get_ticks() - self.release_time > BALL_PICKUP_DELAY: #player can pick up loose ball if pickup delay has passed
            for player in self.game.all_players:
                if player.rect.inflate(-14, 0).colliderect(self.rect):
                    self.give_to(player)
                    break

class Wall(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_walls
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image.fill(GREEN)
        self.rect = self.image.get_rect()
        self.x = x * TILESIZE
        self.y = y * TILESIZE
        self.rect.x = self.x
        self.rect.y = self.y

class Particle(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_particles
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE/8, TILESIZE/8))
        self.image.fill(WHITE)
        self.rect = self.image.get_rect()
        self.vel = vec(randint(-180,180), randint(-180,180)) #sets velocity to any random direction
        self.pos = vec(x,y) #position is the current (x,y) coordinate
        self.speed = 5 #sets speed
        self.countdown = Cooldown()
        self.countdown.event_time = floor(pg.time.get_ticks()/1000)
    def update(self):
        self.countdown.ticking()
        self.pos += self.vel * self.speed * self.game.dt
        if self.countdown.delta > 1:
            self.kill()
        self.rect.x = self.pos.x
        self.rect.y = self.pos.y

class Hoop(Sprite):
    def __init__(self, game, x, y): #method that initializes Sprite, only runs once
        self.groups = game.all_sprites, game.all_hoops #gets all of the sprite images
        Sprite.__init__(self, self.groups) #initializes Sprite
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "hoop_spritesheet.png")) #loads image for Hoop
        self.image = self.spritesheet.get_image(0, 0, 200, 600)
        self.image = pg.transform.scale(self.image, (HOOP_WIDTH, HOOP_HEIGHT)) #scales the image, so it will fit in the game window
        flipped = x >= len(game.map.data[0]) /2 
        if flipped: #checks if hoop will be placed on the right side, so it can mirror the hoop
            self.image = pg.transform.flip(self.image, True, False) #flips image across the vertical axis
            self.side = "right"
        else:
            self.side = "left"
        self.rect = self.image.get_rect() #creates the rectangle based on the size of the final image
        self.pos = vec(x*TILESIZE, y*TILESIZE)
        self.rect.midbottom = (x*TILESIZE + TILESIZE/2, y*TILESIZE) #places hoop on top of "H" tile in map.txt
        #scales width and height
        kx = HOOP_WIDTH / 100
        ky = HOOP_HEIGHT / 300
        #backboard scales
        bx, by, bw, bh = HOOP_BACKBOARD
        bx *= kx
        by *= ky
        bw *= kx
        bh *= ky
        #scale rims
        rx, ry = HOOP_RIM
        rx *= kx
        ry *= ky
        if flipped:
            bx = HOOP_WIDTH - bx - bw
            rx = HOOP_WIDTH - rx
        self.backboard = pg.Rect(round(self.rect.left + bx), round(self.rect.top + by), round(bw), round(bh))
        self.rim = vec(self.rect.left + rx, self.rect.top + ry)
        self.score_range = HOOP_SCORE_HALF * kx
        if flipped:
            self.three_line_x = self.rim.x - THREE_POINT_DISTANCE
        else:
            self.three_line_x = self.rim.x + THREE_POINT_DISTANCE
        #scaling front of rim
        fx, fy, fw, fh, = HOOP_FRONT
        fx *= kx
        fy *= ky
        fw *= kx
        fh *= ky
        if flipped:
            fx = HOOP_WIDTH - fx - fw
        front_rect = pg.Rect(round(fx), round(fy), round(fw), round(fh))
        self.front = self.image.subsurface(front_rect).copy()
        self.front_pos = (self.rect.left + front_rect.left, self.rect.top + front_rect.top)
class Powerup(Sprite): #creates falling powerups
    def __init__(self, game, x, y, powerup_type):
        self.groups = game.all_sprites, game.all_powerups
        Sprite.__init__(self, self.groups)
        self.game = game
        self.powerup_type = powerup_type #stores powerup type
        self.spritesheet = pg.image.load(path.join(self.game.img_dir, "powerup_spritesheet.png")).convert_alpha() #loads transparent images
        if self.powerup_type == "height":
            self.image = self.spritesheet.subsurface((0, 0, 32, 32)).copy()
        else:
            self.image = self.spritesheet.subsurface((32, 0, 32, 32)).copy()
        self.image = pg.transform.scale(self.image, (POWERUP_SIZE, POWERUP_SIZE)) #scales powerup icons
        self.rect = self.image.get_rect()
        self.rect.midtop = (x, y) #sets initial spawning position
        self.pos = vec(self.rect.center)
        self.vel = vec(0,0) #powerups start with no velocity until released
    def update(self):
        old_bottom = self.rect.bottom #stores bottom position before falling
        #applies gravity without exceeding maximum falling speed
        self.vel.y = min(self.vel.y + POWERUP_GRAV, POWERUP_MAX_SPEED)
        self.pos.y += self.vel.y #moves powerup downward
        self.rect.centery = self.pos.y #synchronizes rect with position
        hits = pg.sprite.spritecollide(self, self.game.all_walls, False)
        for wall in hits:
            if old_bottom <= wall.rect.top: #checks if powerup landed on wall
                self.rect.bottom = wall.rect.top #places powerup on top of wall
                self.pos.y = self.rect.centery
                self.vel.y = 0 #stops powerup from falling
                break
        #checks if either player touches powerup
        for player in self.game.all_players:
            if player.rect.inflate(-14, 0).colliderect(self.rect):
                player.get_powerup(self.powerup_type) #activates powerup
                self.game.pickup_snd.play() #plays collection sound
                self.kill() #removes powerup from sprite group