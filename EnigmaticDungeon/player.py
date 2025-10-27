import pygame
import math

class Character(pygame.sprite.Sprite):
    def __init__(self, position, location, health=1000, upgrade_armor=False, choice=1):
        self.location = location
        self.health = health
        self.initial_position = position
        self.choice = choice
        self.is_paused = False
        self.upgrade = upgrade_armor

        self.is_attacking = False
        self.attack_frame_index = 0
        self.attack_frame_counter = 0
        self.attack_frame_rate = 10  # Adjust rate as needed

        self.minions = []  # To store the minions group

        # Load image
        if self.choice == 1:  # Holy Knight choice
            self.health = 10
            self.sheet = pygame.image.load('./img/Heroes/Human-Soldier-Cyan.png')

        # Scale the sprite sheet by 2.5x
        scale_factor = 2.5
        self.sheet = pygame.transform.scale(self.sheet, (
            int(self.sheet.get_width() * scale_factor),
            int(self.sheet.get_height() * scale_factor)
        ))

        # Since the spritesheet is scaled up, update rect sizes
        self.rectWidth = int(32 * scale_factor)   # Now scaled by 2.5
        self.rectHeight = int(32 * scale_factor)  # Now scaled by 2.5

        # Defines area of a single sprite of an image
        self.sheet.set_clip(pygame.Rect(0, 0, self.rectWidth, self.rectHeight))

        # Loads spritesheet images
        self.image = self.sheet.subsurface(self.sheet.get_clip())
        self.rect = self.image.get_rect()

        # Position image on the screen surface
        self.rect.topleft = position

        # Variable for looping the frame sequence
        self.frame = 0

        # Movement speed and direction vectors
        self.speed = 3
        self.direction = pygame.Vector2(0, 0)

        # Animation states (direction-based)
        self.S_states = {i: (i * self.rectWidth, 0, self.rectWidth, self.rectHeight) for i in range(25)}
        self.SE_states = {i: (i * self.rectWidth, self.rectHeight, self.rectWidth, self.rectHeight) for i in range(25)}
        self.E_states = {i: (i * self.rectWidth, self.rectHeight*2, self.rectWidth, self.rectHeight) for i in range(25)}
        self.NE_states = {i: (i * self.rectWidth, self.rectHeight*3, self.rectWidth, self.rectHeight) for i in range(25)}
        self.N_states = {i: (i * self.rectWidth, self.rectHeight*4, self.rectWidth, self.rectHeight) for i in range(25)}
        self.NW_states = {i: (i * self.rectWidth, self.rectHeight*5, self.rectWidth, self.rectHeight) for i in range(25)}
        self.W_states = {i: (i * self.rectWidth, self.rectHeight*6, self.rectWidth, self.rectHeight) for i in range(25)}
        self.SW_states = {i: (i * self.rectWidth, self.rectHeight*7, self.rectWidth, self.rectHeight) for i in range(25)}

        # 2, 3
        self.moving_frames = {
            "S": [self.S_states[2], self.S_states[3]],
            "SE": [self.SE_states[2], self.SE_states[3]],
            "E": [self.E_states[2], self.E_states[3]],
            "NE": [self.NE_states[2], self.NE_states[3]],
            "N": [self.N_states[2], self.N_states[3]],
            "NW": [self.NW_states[2], self.NW_states[3]],
            "W": [self.W_states[2], self.W_states[3]],
            "SW": [self.SW_states[2], self.SW_states[3]]
        }

        # 0, 1
        self.idle_frames = {
            "S": [self.S_states[0], self.S_states[1]],
            "SE": [self.SE_states[0], self.SE_states[1]],
            "E": [self.E_states[0], self.E_states[1]],
            "NE": [self.NE_states[0], self.NE_states[1]],
            "N": [self.N_states[0], self.N_states[1]],
            "NW": [self.NW_states[0], self.NW_states[1]],
            "W": [self.W_states[0], self.W_states[1]],
            "SW": [self.SW_states[0], self.SW_states[1]]
        }

        # 20, 21, 22, 23, 24
        self.death_frames = {
            "S": [self.S_states[20], self.S_states[21], self.S_states[22], self.S_states[23], self.S_states[24]],
            "SE": [self.SE_states[20], self.SE_states[21], self.SE_states[22], self.SE_states[23], self.SE_states[24]],
            "E": [self.E_states[20], self.E_states[21], self.E_states[22], self.E_states[23], self.E_states[24]],
            "NE": [self.NE_states[20], self.NE_states[21], self.NE_states[22], self.NE_states[23], self.NE_states[24]],
            "N": [self.N_states[20], self.N_states[21], self.N_states[22], self.N_states[23], self.N_states[24]],
            "NW": [self.NW_states[20], self.NW_states[21], self.NW_states[22], self.NW_states[23], self.NW_states[24]],
            "W": [self.W_states[20], self.W_states[21], self.W_states[22], self.W_states[23], self.W_states[24]],
            "SW": [self.SW_states[20], self.SW_states[21], self.SW_states[22], self.SW_states[23], self.SW_states[24]]
        }

        # 20
        self.damage_frames = {
            "S": [self.S_states[20]],
            "SE": [self.SE_states[20]],
            "E": [self.E_states[20]],
            "NE": [self.NE_states[20]],
            "N": [self.N_states[20]],
            "NW": [self.NW_states[20]],
            "W": [self.W_states[20]],
            "SW": [self.SW_states[20]]
        }

        # 5, 6, 7
        self.sword_frames = {
            "S": [self.S_states[5], self.S_states[6], self.S_states[7]],
            "SE": [self.SE_states[5], self.SE_states[6], self.SE_states[7]],
            "E": [self.E_states[5], self.E_states[6], self.E_states[7]],
            "NE": [self.NE_states[5], self.NE_states[6], self.NE_states[7]],
            "N": [self.N_states[5], self.N_states[6], self.N_states[7]],
            "NW": [self.NW_states[5], self.NW_states[6], self.NW_states[7]],
            "W": [self.W_states[5], self.W_states[6], self.W_states[7]],
            "SW": [self.SW_states[5], self.SW_states[6], self.SW_states[7]]
        }

        # Store state mappings for easy access
        self.state_mappings = {
            "S": self.S_states,
            "SE": self.SE_states,
            "E": self.E_states,
            "NE": self.NE_states,
            "N": self.N_states,
            "NW": self.NW_states,
            "W": self.W_states,
            "SW": self.SW_states
        }

        # Current direction
        self.current_direction = "S"  # Default to south

        # Idle frame control
        self.idle_frame_index = 0
        self.idle_frame_counter = 0  # This will control how fast we switch between idle frames
        self.idle_frame_rate = 30  # Change idle frame every 10 updates

        # Moving frame control
        self.moving_frame_index = 0
        self.moving_frame_counter = 0
        self.moving_frame_rate = 15

        self.attack_hitbox = pygame.Rect(self.rect.x, self.rect.y, 50, 50)  # Set the hitbox for the attack

    def draw_hitbox(self, screen):
        """Draw the attack hitbox for debugging purposes."""
        if self.is_attacking:
            # Draw the hitbox as a transparent red rectangle
            pygame.draw.rect(screen, (255, 0, 0, 128), self.attack_hitbox, 2)  # Adjust thickness as needed

    
    def attack(self):
        """Trigger an attack animation based on the current choice."""
        if self.location == "Dungeon":
            if not self.is_attacking:  # Prevent interrupting an ongoing attack
                self.is_attacking = True
                self.attack_frame_index = 0
                self.attack_frame_counter = 0
                
            # Update the hitbox position and size
            if self.current_direction == "S":
                self.attack_hitbox.topleft = (self.rect.centerx - 30, self.rect.bottom)
            elif self.current_direction == "N":
                self.attack_hitbox.topleft = (self.rect.centerx - 30, self.rect.top - self.attack_hitbox.height)
            elif self.current_direction == "E":
                self.attack_hitbox.topleft = (self.rect.right, self.rect.centery - 30)
            elif self.current_direction == "W":
                self.attack_hitbox.topleft = (self.rect.left - self.attack_hitbox.width, self.rect.centery - 30)

            if self.choice == 1:  # Sword
                self.play_sword_animation()
                self.attack_hitbox.width = 60  # Adjust width for sword
                self.attack_hitbox.height = 60  # Adjust height for sword
                self.damage_minions(1)

    def damage_minions(self, damage):
        """Apply damage to the first minion found within the attack hitbox."""
        colliding_minions = [minion for minion in self.minions if self.attack_hitbox.colliderect(minion.rect)]
        
        if colliding_minions:
            # Target the first minion in the colliding list
            target_minion = colliding_minions[0]
            target_minion.take_damage(damage)
            print(f"Minion hit! Health now: {target_minion.health}")  # Debugging
            if target_minion.health <= 0:
                self.minions.remove(target_minion)
        else:
            print("No minion hit.")


    def play_sword_animation(self):
        """Play the sword animation for the current direction."""
        frames = self.sword_frames[self.current_direction]  # Access frames for the current direction
        for frame in frames:
            self.clip(frame)  # Set the clip to the current frame
            self.image = self.sheet.subsurface(self.sheet.get_clip())
            pygame.display.flip()  # Update the display
            pygame.time.delay(10)  # Delay between frames (adjust as needed)

    def reset_position(self):
        """Reset the character's position to the initial position."""
        self.rect.topleft = self.initial_position

    def take_damage(self, amount):
        """Decreases the player's health by the specified amount."""
        self.health -= amount
        print(f"Player takes {amount} damage! Health is now {self.health}.")
        frames = self.damage_frames[self.current_direction]
        for frame in frames:
            self.clip(frame)  # Set the clip to the current frame
            self.image = self.sheet.subsurface(self.sheet.get_clip())
            pygame.display.flip()  # Update the display
            pygame.time.delay(5)  # Delay between frames (adjust as needed)

        # Update the sprite's image to show the damage frame
        self.image = self.sheet.subsurface(self.sheet.get_clip())

        if self.health <= 0:
            self.play_death_animation()

    def play_death_animation(self):
        """Play the death animation for the current direction."""
        # Get the death frames for the current direction
        frames = self.death_frames[self.current_direction]
        
        for frame in frames:
            self.clip(frame)  # Set the clip to the current frame
            self.image = self.sheet.subsurface(self.sheet.get_clip())
            pygame.display.flip()  # Update the display
            pygame.time.delay(10)  # Delay between frames (adjust as needed)
        

    def get_frame(self, frame_set):
        # Looping the sprite sequences.
        self.frame += 1

        # If loop index is higher than the size of the frame, return to the first frame
        if self.frame > (len(frame_set) - 1):
            self.frame = 0
        return frame_set[self.frame]

    def clip(self, clipped_rect):
        if isinstance(clipped_rect, dict):
            self.sheet.set_clip(pygame.Rect(self.get_frame(clipped_rect)))
        else:
            self.sheet.set_clip(pygame.Rect(clipped_rect))
        return clipped_rect

    def update(self, keys, mouse_pos):
        if not self.is_paused:
            # WASD movement control
            self.direction.x = (keys[pygame.K_d] - keys[pygame.K_a]) * self.speed
            self.direction.y = (keys[pygame.K_s] - keys[pygame.K_w]) * self.speed

            # Determine if the character is moving
            is_moving = self.direction.x != 0 or self.direction.y != 0

            # Update the heading based on the mouse position
            self.update_heading(mouse_pos)

            # Check if the attack key is pressed
            is_attacking = keys[pygame.K_SPACE]

            # Handle movement and attack simultaneously
            if is_attacking:
                self.attack()  # Play the attack animation

            if is_moving:
                # Update the character's position
                self.rect.x += self.direction.x
                self.rect.y += self.direction.y
                if not is_attacking:  # Don't override attack animation with movement animation
                    self.update_moving_frame()
            elif not is_attacking:
                # Idle state, alternate between idle frames
                self.update_idle_frame()

            # Update the sprite's image
            self.image = self.sheet.subsurface(self.sheet.get_clip())

    def set_minion(self, minions):
        self.minions = minions

    def update_attack_frame(self):
        """Update the attack animation frame-by-frame."""
        # Select the appropriate attack frames based on the current choice
        if self.choice == 1:  # Sword attack
            frames = self.sword_frames[self.current_direction]
        elif self.choice == 2:  # Bow attack
            frames = self.bow_frames[self.current_direction]
        elif self.choice == 3:  # Mage attack
            frames = self.mage_frames[self.current_direction]
        else:
            return  # Invalid choice

        # Update frame counter
        self.attack_frame_counter += 1
        if self.attack_frame_counter >= self.attack_frame_rate:
            self.attack_frame_counter = 0
            self.attack_frame_index += 1

            if self.attack_frame_index >= len(frames):
                self.attack_frame_index = 0
                self.is_attacking = False  # Attack finished

        if self.is_attacking:
            self.clip(frames[self.attack_frame_index])

    def update_idle_frame(self):
        """Update idle frame alternating between frames 0 and 1 for the current direction."""
        # Increase idle frame counter
        self.idle_frame_counter += 1

        # Switch frames after a certain number of updates (idle_frame_rate)
        if self.idle_frame_counter >= self.idle_frame_rate:
            self.idle_frame_counter = 0  # Reset counter
            # Toggle between frame 0 and 1
            self.idle_frame_index = 1 - self.idle_frame_index  # This toggles between 0 and 1

        # Set the current idle frame for the direction
        self.clip(self.idle_frames[self.current_direction][self.idle_frame_index])

    def update_moving_frame(self):
        """Update moving frame alternating between frames 2 and 3 for the current direction."""
        # Increase the moving frame counter
        self.moving_frame_counter += 1

        # Switch frames after a certain number of updates (moving_frame_rate)
        if self.moving_frame_counter >= self.moving_frame_rate:
            self.moving_frame_counter = 0  # Reset counter
            # Toggle between frame 2 and 3
            self.moving_frame_index = 2 if self.moving_frame_index == 3 else 3

        # Set the current moving frame for the direction
        self.clip(self.moving_frames[self.current_direction][self.moving_frame_index - 2])

    def move_player_towards(target_pos):
        # Calculate direction vector and move towards the target
        dx = target_pos[0] - player.rect.centerx
        dy = target_pos[1] - player.rect.centery
        distance = (dx**2 + dy**2)**0.5  # Calculate distance to target

        if distance > 1:  # Only move if the player is not at the destination
            move_speed = 5
            player.rect.centerx += int(move_speed * (dx / distance))
            player.rect.centery += int(move_speed * (dy / distance))

    def update_heading(self, mouse_pos):
        """ Updates the character's heading and animation based on the mouse position. """
        # Calculate angle between the character and the mouse cursor
        dx = mouse_pos[0] - self.rect.centerx
        dy = mouse_pos[1] - self.rect.centery
        angle = math.degrees(math.atan2(-dy, dx)) % 360

        # Map angle to direction (8 directions)
        if 22.5 <= angle < 67.5:
            direction = "NE"
        elif 67.5 <= angle < 112.5:
            direction = "N"
        elif 112.5 <= angle < 157.5:
            direction = "NW"
        elif 157.5 <= angle < 202.5:
            direction = "W"
        elif 202.5 <= angle < 247.5:
            direction = "SW"
        elif 247.5 <= angle < 292.5:
            direction = "S"
        elif 292.5 <= angle < 337.5:
            direction = "SE"
        else:
            direction = "E"

        # Update current direction and animate accordingly
        self.current_direction = direction

        if self.direction.magnitude() > 0:  # If moving, use animated frames
            self.update_moving_frame()
        else:  # If idle, use the idle frame (updated in update_idle_frame)
            self.update_idle_frame()
