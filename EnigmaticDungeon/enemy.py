import pygame
import math
import time
import random

class Minion(pygame.sprite.Sprite):
    def __init__(self, position, player, choice, collision_range=16, speed=2, damage_cooldown=1):
        super().__init__()

        self.choice = choice
        self.collision_range = collision_range
        self.damage_done = False
        self.initial_position = position

        # Health property
        self.health = 3  # Set initial health for minions (e.g., 3 for slime)
        self.is_alive = True  # State to check if the minion is alive

        # Cooldown logic for damage
        self.damage_cooldown = damage_cooldown
        self.last_damage_time = 0

        # Common attributes
        self.is_spawning = False
        self.is_moving = True
        self.is_dying = False

        # Initialize slime
        if choice == 1:  
            self.initialize_slime()

        # Initialize skeleton
        elif choice == 2:
            self.initialize_skeleton()

        self.hitbox = self.rect.inflate(2,2)

    def take_damage(self, damage):
        """Reduce the minion's health when damaged."""
        self.health -= damage
        if self.health <= 0:
            self.die()

    def check_player_attack(self, player_attack_rect):
        """Check if the player's attack intersects with the minion's hitbox."""
        if self.is_alive and self.hitbox.colliderect(player_attack_rect):
            self.take_damage(player_attack_rect.damage)  # Use the damage property from the player's attack

    def update(self, player, player_attack_rect=None):
        """Update the minion, allowing player attacks to affect it."""
        if not self.is_alive:
            self.update_death_animation()
            return
        
        # If there's a player attack, check for collisions with the minion
        if player_attack_rect:
            self.check_player_attack(player_attack_rect)

        self.update_animation()
        if self.is_moving and not self.is_dying:
            self.move_towards_player(player)
        self.check_collision_with_player(player)

    def initialize_slime(self):
        """Initialize the slime minion."""
        self.sheet = pygame.image.load('./img/Enemy/Slime/Slime.png')

        # Scale the sprite sheet by 2.5x
        scale_factor = 2.5
        self.sheet = pygame.transform.scale(self.sheet, (
            int(self.sheet.get_width() * scale_factor),
            int(self.sheet.get_height() * scale_factor)
        ))

        self.rectWidth = int(32 * scale_factor)
        self.rectHeight = int(32 * scale_factor)

        self.frames = [(i * self.rectWidth, 0, self.rectWidth, self.rectHeight) for i in range(8)]
        self.death_frames = [(i * self.rectWidth, 0, self.rectWidth, self.rectHeight) for i in range(10, 14)]
        self.total_frames = 8

        self.sheet.set_clip(pygame.Rect(self.frames[0]))

        self.image = self.sheet.subsurface(self.sheet.get_clip())
        self.rect = self.image.get_rect()
        self.rect.topleft = self.initial_position

        # Animation controls
        self.frame = 0
        self.frame_delay = 10
        self.frame_counter = 0

        self.speed = 2

    def initialize_skeleton(self):
        """Initialize the skeleton minion."""
        self.sheet = pygame.image.load('./img/Enemy/SkeletonCrew/Skeleton/Skeleton.png')

        scale_factor = 1
        self.sheet = pygame.transform.scale(self.sheet, (
            int(self.sheet.get_width() * scale_factor),
            int(self.sheet.get_height() * scale_factor)
        ))

        self.rectWidth = int(32 * scale_factor)
        self.rectHeight = int(50 * scale_factor)

        self.spawn_frames = [(i * self.rectWidth, 0, self.rectWidth, self.rectHeight) for i in range(4)]
        self.move_frames = [(i * self.rectWidth, 0, self.rectWidth, self.rectHeight) for i in range(4, 13)]
        self.death_frames = [(i * self.rectWidth, 0, self.rectWidth, self.rectHeight) for i in range(14, 20)]

        self.current_frames = self.spawn_frames
        self.sheet.set_clip(pygame.Rect(self.current_frames[0]))

        self.image = self.sheet.subsurface(self.sheet.get_clip())
        self.rect = self.image.get_rect()
        self.rect.topleft = self.initial_position

        self.frame = 0
        self.frame_delay = 10
        self.frame_counter = 0

        self.is_spawning = True
        self.is_moving = False
        self.is_dying = False
        self.speed = 2
        self.health = 2

    def update(self, player):
        """Update the minion to move toward the player's position and animate it."""
        # Check if the minion is alive
        if not self.is_alive:
            self.update_death_animation()
            return  # If dead, skip further updates

        # Handle animation updates
        self.update_animation()

        # Move toward the player if the skeleton is not spawning or dying
        if self.is_moving and not self.is_dying:
            self.move_towards_player(player)

        # Check for collision with the player
        self.check_collision_with_player(player)

    def check_collision_with_player(self, player):
        """Check if the enemy is within range of the player to stop movement and deal damage."""
        player_position = player.rect.center
        enemy_position = self.rect.center

        # Calculate the distance between the player and the enemy
        distance = math.hypot(player_position[0] - enemy_position[0], player_position[1] - enemy_position[1])

        # If within collision range and alive, deal damage
        if distance <= self.collision_range and self.is_alive:
            self.on_collision(player)

    def on_collision(self, player):
        """Handle what happens when a collision occurs."""
        current_time = time.time()  # Get the current time

        # Check if the cooldown has passed before applying damage
        if current_time - self.last_damage_time >= self.damage_cooldown:
            player.take_damage(1)  # Deal 1 damage to the player
            self.last_damage_time = current_time  # Reset the last damage time

    def move_towards_player(self, player):
        """Moves the minion toward the player."""
        player_position = player.rect.center
        dx = player_position[0] - self.rect.centerx
        dy = player_position[1] - self.rect.centery
        distance = math.hypot(dx, dy)

        if distance > self.collision_range:
            direction_x = dx / distance
            direction_y = dy / distance
            self.rect.x += direction_x * self.speed
            self.rect.y += direction_y * self.speed

    def update_animation(self):
        """Updates the minion's animation based on its current state."""
        self.frame_counter += 1
        if self.frame_counter >= self.frame_delay:
            self.frame_counter = 0
            self.frame += 1

            if self.choice == 1:  # Slime animation
                if self.is_alive:
                    self.frame = (self.frame + 1) % self.total_frames

                    # Skip frame 6
                    if self.frame == 6:
                        self.frame = (self.frame + 1) % self.total_frames

                    self.sheet.set_clip(pygame.Rect(self.frames[self.frame]))
                    self.image = self.sheet.subsurface(self.sheet.get_clip())
                else:
                    self.update_death_animation()

            elif self.choice == 2:  # Skeleton animation
                if self.is_spawning:
                    if self.frame >= len(self.spawn_frames):
                        self.is_spawning = False
                        self.is_moving = True
                        self.current_frames = self.move_frames
                        self.frame = 0
                elif self.is_moving:
                    if self.frame >= len(self.move_frames):
                        self.frame = 0
                elif self.is_dying:
                    if self.frame >= len(self.death_frames):
                        self.frame = len(self.death_frames) - 1

                self.sheet.set_clip(pygame.Rect(self.current_frames[self.frame]))
                self.image = self.sheet.subsurface(self.sheet.get_clip())

    def die(self):
        """Switch to the death animation."""
        if self.choice == 1:  # Slime
            self.is_alive = False
            self.is_dying = True
            self.current_frames = self.death_frames
            self.frame = 0
        elif self.choice == 2:  # Skeleton
            self.is_dying = True
            self.is_moving = False
            self.current_frames = self.death_frames
            self.frame = 0

    def update_death_animation(self):
        """Handles the death animation logic."""
        if self.choice == 1:  # For Slime
            if self.is_dying:
                if self.frame >= len(self.death_frames):
                    self.frame = len(self.death_frames) - 1
                    self.is_alive = False  # Mark as dead after death animation
                self.sheet.set_clip(pygame.Rect(self.death_frames[self.frame]))
                self.image = self.sheet.subsurface(self.sheet.get_clip())

        elif self.choice == 2:  # For Skeleton
            if self.is_dying:
                if self.frame >= len(self.death_frames):
                    self.frame = len(self.death_frames) - 1
                self.sheet.set_clip(pygame.Rect(self.death_frames[self.frame]))
                self.image = self.sheet.subsurface(self.sheet.get_clip())

class Boss:
    def __init__(self, health=1000):
        self.health = health
        self.phase = 1  # Example for future multi-phase logic
        self.minion_spawn_rate = 3  # Spawn a minion every 3 seconds
        self.last_spawn_time = 0  # Tracks when the last minion was spawned
        self.defeated = False

    def update(self, current_time, minions, player):
        """Update the boss logic, including minion spawning and phase handling."""
        if self.defeated:
            return

        # Check for minion spawn
        if current_time - self.last_spawn_time >= self.minion_spawn_rate:
            self.spawn_minion(minions, player)
            self.last_spawn_time = current_time

        # Placeholder for additional boss logic, like phases or attacks
        self.handle_phases()

    def spawn_minion(self, minions, player):
        """Spawn a new minion for the boss to attack the player."""
        minion_position = (
            random.randint(50, 1280 - 50),
            random.randint(150, 720 - 50)  # Avoid spawning in the boss area
        )
        minions.add(Minion(minion_position, player, 2))

    def handle_phases(self):
        """Placeholder for handling boss phases."""
        if self.health <= 500 and self.phase == 1:
            self.phase = 2
            print("Boss has entered phase 2!")
        if self.health <= 0:
            self.defeated = True
            print("Boss has been defeated!")

    def take_damage(self, damage):
        """Reduce boss health when damaged."""
        self.health -= damage
        print(f"Boss takes {damage} damage! Health is now {self.health}.")
        if self.health <= 0:
            self.defeated = True

