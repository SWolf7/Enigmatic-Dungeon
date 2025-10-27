import pygame
from player import Character
from enemy import Minion
from enemy import Boss
import random
import sys
import time

pygame.init()

# Constants
FPS = 60
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720

# inventory 
gold = 0
bones = 0
slime = 0
bag_count = 1
upgraded_armor = False

# Create screen
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Enigmatic Dungeon")

clock = pygame.time.Clock()

game_font = pygame.font.Font(None, 50)

# Colors
WHITE = (255, 255, 255)
BLACK = (0,0,0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)

selected_character_index = 0


def boss_screen(player):
    global bones, slime, bag_count
    
    # Constants and objects
    BOSS_AREA_HEIGHT = 100
    PORTAL_RADIUS = 20
    PORTAL_POSITIONS = [
        (SCREEN_WIDTH // 3, SCREEN_HEIGHT // 2 - 50),
        (2 * SCREEN_WIDTH // 3, SCREEN_HEIGHT // 2 - 50),
        (SCREEN_WIDTH // 3, SCREEN_HEIGHT // 2 + 50),
        (2 * SCREEN_WIDTH // 3, SCREEN_HEIGHT // 2 + 50),
        (SCREEN_WIDTH // 4, SCREEN_HEIGHT // 3),
        (3 * SCREEN_WIDTH // 4, SCREEN_HEIGHT // 3),
    ]
    BOSS_DURATION = 60
    start_time = time.time()

    # Boss and minions
    boss = Boss(health=1000)
    minions = pygame.sprite.Group()

    # Collision boundaries
    screen_bounds = pygame.Rect(100, 0, SCREEN_WIDTH - 200, SCREEN_HEIGHT)
    boss_area_collision = pygame.Rect(0, 0, SCREEN_WIDTH, BOSS_AREA_HEIGHT)
    portal_collisions = [pygame.Rect(x - PORTAL_RADIUS, y - PORTAL_RADIUS, PORTAL_RADIUS * 2, PORTAL_RADIUS * 2) for x, y in PORTAL_POSITIONS]

    # Door setup (hidden until the boss is defeated)
    door_visible = False
    door_rect = pygame.Rect(SCREEN_WIDTH // 2 - 50, SCREEN_HEIGHT - 120, 100, 100)  # Centered door at the bottom

    running = True
    bg = pygame.image.load('./img/bg/boss_room.png')
    bg = pygame.transform.scale(bg, (1280, 720))
    while running:
        clock.tick(FPS)

        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # Update logic
        keys = pygame.key.get_pressed()
        mouse_pos = pygame.mouse.get_pos()
        current_time = time.time()

        player.update(keys, mouse_pos)
        boss.update(current_time, minions, player)
        minions.update(player)

        # Handle collisions
        if not screen_bounds.contains(player.rect):
            player.rect.clamp_ip(screen_bounds)
        if boss_area_collision.colliderect(player.rect):
            player.rect.top = boss_area_collision.bottom
        # Portal collision
        for portal in portal_collisions:
            if portal.colliderect(player.rect):
                # Resolve collision based on movement direction
                if player.direction.x > 0:  # Moving right
                    player.rect.right = portal.left
                elif player.direction.x < 0:  # Moving left
                    player.rect.left = portal.right
                if player.direction.y > 0:  # Moving down
                    player.rect.bottom = portal.top
                elif player.direction.y < 0:  # Moving up
                    player.rect.top = portal.bottom

        # Check if the elapsed time has reached the boss duration
        if time.time() - start_time >= BOSS_DURATION:
            for minion in minions:
                minions.remove(minion)
            door_visible = True  # Show the door
            bones = 100 * bag_count

        # Check for player interaction with the door
        if door_visible and player.rect.colliderect(door_rect):
            print("Returning to level select...")
            level_selection_screen(player)  # Transition directly to level selection
            return

        # Drawing
        screen.blit(bg, (0,0))
        screen.blit(player.image, player.rect)
        minions.draw(screen)
        for portal in portal_collisions:
            pygame.draw.circle(screen, (150, 150, 150), portal.center, PORTAL_RADIUS)

        # Draw door if visible
        if door_visible:
            pygame.draw.rect(screen, (150, 75, 0), door_rect)  # Brown door 
            
        # Check for game over
        if player.health <= 0:
            pygame.time.delay(1000)
            choice = game_over_screen()
            
        # Drawing instructions
        instructions_text = game_font.render("w, a, s, d : Move | Space to attack", True, BLACK)
        screen.blit(instructions_text, (SCREEN_WIDTH // 2 - instructions_text.get_width() // 2, SCREEN_HEIGHT - 50))

        draw_inventory()
        pygame.display.flip()


def introduction_screen():
    bg = pygame.image.load('./img/bg/thumb.png')
    bg = pygame.transform.scale(bg, (1280, 720))
    while True:
        
        # Define buttons for New Game and Load Game
        new_game_button = pygame.Rect(SCREEN_WIDTH // 3 - 150, SCREEN_HEIGHT // 2 + 150, 300, 50)

        # Draw buttons
        pygame.draw.rect(screen, GREEN, new_game_button)

        # Render button text
        new_game_text = game_font.render("New Game", True, WHITE)
        
        screen.blit(bg, (0, 0))


        screen.blit(new_game_text, (new_game_button.x + 90, new_game_button.y + 10))

        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                if new_game_button.collidepoint(mouse_pos):
                    return "new_game"

        pygame.display.update()

# Function to display the level selection screen
def level_selection_screen(player):
    screen_bounds = pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)

    # Define path points
    path_start = (50, SCREEN_HEIGHT // 2 + 55)
    guild_pos = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 55)  # Guild position
    dungeon_pos = (3 * SCREEN_WIDTH // 4, SCREEN_HEIGHT // 2 + 55)  # Dungeon position

    stop_names = ["Guild", "Dungeon"]  # Names of levels
    path_points = [path_start, guild_pos, dungeon_pos]  # List of points
    current_stop_index = 0  # Start at the first stop (path_start)

    # Place player at the starting position
    player.rect.center = path_start
    player_speed = 3  # Movement speed of the player
    moving_to_next_stop = False  # Whether player is currently moving towards the next stop

    # Variable to track the spoofed mouse's destination (bottom of the screen)
    spoofed_mouse_pos = path_start  # Start spoofing mouse at the path_start
    
    bg = pygame.image.load('./img/bg/level_select.png')
    bg = pygame.transform.scale(bg, (1280, 720))

    while True:
        clock.tick(FPS)
        screen.blit(bg, (0, 0))

        # Draw path and stops
        for i, point in enumerate(path_points):
            if i > 0:  # Add stop names for Guild and Dungeon
                stop_text = game_font.render(stop_names[i - 1], True, WHITE)
                if i == 1:
                    screen.blit(stop_text, (point[0] - stop_text.get_width() // 2, point[1] - 200))
                else:
                    screen.blit(stop_text, (point[0] - stop_text.get_width() // 2 + 50, point[1] - 100))

        # Draw player
        screen.blit(player.image, player.rect)

        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            # Handle mouse click to enter levels
            if event.type == pygame.MOUSEBUTTONDOWN:
                if player.rect.collidepoint(event.pos):
                    if current_stop_index == 1:  # Guild
                        return "Guild"
                    elif current_stop_index == 2:  # Dungeon
                        return "Dungeon"
                    
        if not screen_bounds.contains(player.rect):
            player.rect.clamp_ip(screen_bounds)

        keys = pygame.key.get_pressed()

        # Only move if not already moving to a next stop (i.e., no overriding of pathing)
        if not moving_to_next_stop:
            if (keys[pygame.K_RIGHT] or keys[pygame.K_d]) and current_stop_index < len(path_points) - 1:
                # Move right to the next point (Guild or Dungeon)
                current_stop_index += 1
                moving_to_next_stop = True  # Start moving to the next stop
                spoofed_mouse_pos = path_points[current_stop_index]  # Update spoofed mouse to next stop

            elif (keys[pygame.K_LEFT] or keys[pygame.K_a]) and current_stop_index > 0:
                # Move left to the previous point (path_start or Guild)
                current_stop_index -= 1
                moving_to_next_stop = True  # Start moving to the previous stop
                spoofed_mouse_pos = path_points[current_stop_index]  # Update spoofed mouse to previous stop

        # Simulate movement towards the target point
        if moving_to_next_stop:
            target_pos = path_points[current_stop_index]
            dx = target_pos[0] - player.rect.centerx
            dy = target_pos[1] - player.rect.centery
            distance = (dx**2 + dy**2)**0.5

            if distance < 5:  # If close enough to target, stop moving
                player.rect.center = target_pos
                moving_to_next_stop = False  # Stop moving once we reach the target point
                # Once the player reaches a stop, simulate mouse movement to the bottom of the screen
                spoofed_mouse_pos = (target_pos[0], SCREEN_HEIGHT - 1)  # Point spoofed mouse below the current position
            else:
                # Normalize movement and update position
                step_size = player_speed
                player.rect.centerx += int(step_size * (dx / distance))
                player.rect.centery += int(step_size * (dy / distance))

        # Update the player with the spoofed mouse position
        player.update(keys, spoofed_mouse_pos)

        # Drawing instructions
        instructions_text = game_font.render("Left/Right Arrow Keys: Move | Click mouse to Enter", True, BLACK)
        screen.blit(instructions_text, (SCREEN_WIDTH // 2 - instructions_text.get_width() // 2, SCREEN_HEIGHT - 50))

        draw_inventory()
        pygame.display.update()

def guild_screen(player):
    screen_bounds = pygame.Rect(SCREEN_WIDTH // 2 - 50, 0 + 150, 150, SCREEN_HEIGHT)
    # Set the player's starting position at the "door" (bottom middle)
    entry_position = (SCREEN_WIDTH // 2, SCREEN_HEIGHT - 40)
    player.rect.center = entry_position

    # Define the receptionist (NPC)
    npc_position = (SCREEN_WIDTH // 2 + 15, SCREEN_HEIGHT // 3)
    npc = pygame.sprite.Sprite()
    npc.image = pygame.image.load('./img/Heroes/reception.png')
    # Get the original dimensions of the image
    original_width, original_height = npc.image.get_size()

    # Calculate the new dimensions (2.5 times the size)
    new_width = int(original_width * 2.5)
    new_height = int(original_height * 2.5)
    npc.image = pygame.transform.scale(npc.image, (new_width, new_height))
    npc.rect = npc.image.get_rect(center=npc_position)

    # Define a "proximity zone" for the NPC (inflate horizontally more)
    npc_proximity_rect = npc.rect.inflate(200, 100)  # Increased horizontal zone

    # Define a "clickable interaction zone" larger than the NPC's proximity zone
    interaction_zone = npc_proximity_rect.inflate(50, 50)  # Inflate the zone by 50 pixels in all directions

    # Define the exit zone at the bottom middle of the screen
    exit_zone = pygame.Rect(SCREEN_WIDTH // 2 - 50, SCREEN_HEIGHT - 20, 100, 20)

    # State: automatic movement to exit the "entry zone"
    moving_out_of_zone = True
    move_speed = 5  # Speed of automatic movement
    bg = pygame.image.load('./img/bg/guild.png')
    bg = pygame.transform.scale(bg, (1280, 720))

    while True:
        clock.tick(FPS)


        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            # Check for interaction within proximity of the NPC
            if event.type == pygame.MOUSEBUTTONDOWN and not moving_out_of_zone:
                if player.rect.colliderect(interaction_zone):  # Check for interaction with the larger zone
                    open_vendor_menu(player)
                    
        if not screen_bounds.contains(player.rect):
            player.rect.clamp_ip(screen_bounds)

        # Automatic movement to exit the entry zone
        if moving_out_of_zone:
            target_y = SCREEN_HEIGHT - 80  # Move player out of the exit zone
            if player.rect.centery > target_y:
                player.rect.centery -= move_speed  # Move upward
            else:
                moving_out_of_zone = False  # End automatic movement
        else:
            # Player movement once automatic movement is complete
            keys = pygame.key.get_pressed()
            original_position = player.rect.topleft
            player.update(keys, pygame.mouse.get_pos())

            # Prevent walking back through the door until the player moves away
            if player.rect.colliderect(exit_zone):
                return  # Exit the guild and return to the previous screen

            # Prevent the player from moving into the NPC's proximity zone (without teleporting)
            if player.rect.colliderect(npc_proximity_rect):
                # Check the direction of movement and block the player accordingly
                if player.rect.right > npc_proximity_rect.left and player.rect.left < npc_proximity_rect.left:
                    player.rect.right = npc_proximity_rect.left  # Prevent rightward movement
                elif player.rect.left < npc_proximity_rect.right and player.rect.right > npc_proximity_rect.right:
                    player.rect.left = npc_proximity_rect.right  # Prevent leftward movement
                if player.rect.bottom > npc_proximity_rect.top and player.rect.top < npc_proximity_rect.top:
                    player.rect.bottom = npc_proximity_rect.top  # Prevent downward movement
                elif player.rect.top < npc_proximity_rect.bottom and player.rect.bottom > npc_proximity_rect.bottom:
                    player.rect.top = npc_proximity_rect.bottom  # Prevent upward movement
            else:
                # Player movement when not colliding with the NPC's proximity zone
                player.update(keys, pygame.mouse.get_pos())

        # Drawing
        screen.blit(bg, (0, 0))
        screen.blit(player.image, player.rect)  # Draw the player
        screen.blit(npc.image, npc.rect)  # Draw the NPC

        # Display interaction hint if near the NPC's clickable area
        if player.rect.colliderect(interaction_zone) and not moving_out_of_zone:
            interaction_text = game_font.render("Click to interact", True, WHITE)
            text_rect = interaction_text.get_rect(center=(npc.rect.centerx, npc.rect.top - 30))
            screen.blit(interaction_text, text_rect)

        draw_inventory()
        pygame.display.update()

# Vendor menu function
def open_vendor_menu(player):
    global upgraded_armor, bag_count, gold, bones, slime  # Access global variables
    bg = pygame.image.load('./img/bg/vendor.png')
    bg = pygame.transform.scale(bg, (1280, 720))

    while True:
        screen.fill((30, 30, 30))  # Dark background for the vendor menu

        # Render vendor menu title
        title_text = game_font.render("Vendor Menu", True, WHITE)
        screen.blit(title_text, (SCREEN_WIDTH // 2 - title_text.get_width() // 2, SCREEN_HEIGHT // 6))

        # Define menu buttons
        armor_upgrade_button = pygame.Rect(SCREEN_WIDTH // 3 - 90, SCREEN_HEIGHT // 5, 300, 50)
        bag_upgrade_button = pygame.Rect(SCREEN_WIDTH // 3 - 90, SCREEN_HEIGHT // 5 + 100, 300, 50)
        sell_bones_button = pygame.Rect(SCREEN_WIDTH // 3 - 90, SCREEN_HEIGHT // 5 + 200, 300, 50)
        sell_slime_button = pygame.Rect(SCREEN_WIDTH // 3 - 90, SCREEN_HEIGHT // 5 + 300, 300, 50)
        exit_button = pygame.Rect(SCREEN_WIDTH // 3 - 175, SCREEN_HEIGHT // 5 + 400, 300, 50)

        # Render button text
        armor_text = game_font.render("Buy Armor 100g", True, WHITE)
        bag_text = game_font.render("Buy Bag 50g", True, WHITE)
        sell_bones_text = game_font.render("Sell Bones 2g", True, WHITE)
        sell_slime_text = game_font.render("Sell Slime 1g", True, WHITE)
        exit_text = game_font.render("Exit", True, WHITE)
        
        screen.blit(bg, (0, 0))


        screen.blit(armor_text, (armor_upgrade_button.x + 15, armor_upgrade_button.y + 10))
        screen.blit(bag_text, (bag_upgrade_button.x + 15, bag_upgrade_button.y + 10))
        screen.blit(sell_bones_text, (sell_bones_button.x + 15, sell_bones_button.y + 10))
        screen.blit(sell_slime_text, (sell_slime_button.x + 15, sell_slime_button.y + 10))
        screen.blit(exit_text, (exit_button.x + 100, exit_button.y + 10))
        
        # Event handling for vendor menu
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()

                # Buy Armor Upgrade
                if armor_upgrade_button.collidepoint(mouse_pos) and gold >= 100:
                    upgraded_armor = True
                    player.upgrade = True
                    if player.choice == 1:  # Holy Knight choice
                        player.health = 20
                        player.sheet = pygame.image.load('./img/Heroes/Human-Soldier-Red.png')
                    # Scale the sprite sheet by 2.5x
                    scale_factor = 2.5
                    player.sheet = pygame.transform.scale(player.sheet, (
                        int(player.sheet.get_width() * scale_factor),
                        int(player.sheet.get_height() * scale_factor)
                    ))
                    gold -= 100

                # Buy Bag Upgrade
                if bag_upgrade_button.collidepoint(mouse_pos) and gold >= 50:
                    bag_count += 1
                    gold -= 50

                # Sell Bones
                if sell_bones_button.collidepoint(mouse_pos) and bones > 0:
                    gold += bones * 2  # Sell all bones for 2 gold each
                    bones = 0  # Reset bones count

                # Sell Slime
                if sell_slime_button.collidepoint(mouse_pos) and slime > 0:
                    gold += slime * 1  # Sell all slime for 1 gold each
                    slime = 0  # Reset slime count

                # Exit Vendor Menu
                if exit_button.collidepoint(mouse_pos):
                    return  # Exit the vendor menu

        draw_inventory()  # Optional: Show the updated inventory on the screen

        pygame.display.update()

def temp_screen(player):
    screen.fill((0, 0, 0))  # Fill the screen with black
    
    # Render the messages
    message1 = game_font.render("YOU MUST SURVIVE.", True, WHITE)
    message2 = game_font.render("THE ENEMIES ARE TOO STRONG", True, WHITE)
    
    # Position the messages on the screen
    screen.blit(message1, (SCREEN_WIDTH // 2 - message1.get_width() // 2, SCREEN_HEIGHT // 2 - 25))
    screen.blit(message2, (SCREEN_WIDTH // 2 - message2.get_width() // 2, SCREEN_HEIGHT // 2 + 25))
    
    pygame.display.flip()  # Update the display to show the messages
    pygame.time.delay(1500)  # Wait for 1000 milliseconds (1 second)

    # Transition to the boss screen
    boss_screen(player)


# Dungeon screen function
def dungeon_screen(player):
    global bones, slime
    screen_bounds = pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)

    # Initialize enemies and minions
    minions = pygame.sprite.Group()
    minion1 = Minion((100, 100), player, random.randint(1, 2), 16)
    minion2 = Minion((200, 200), player, random.randint(1, 2), 16)
    minions.add(minion1, minion2)

    player.set_minion(minions)
    
    bg = pygame.image.load('./img/bg/dungeon.png')
    bg = pygame.transform.scale(bg, (1280, 720))

    player.in_dungeon = True
    door = None  # Placeholder for the door
    door_rect = pygame.Rect(400, 300, 50, 100)  # Placeholder door position and size

    while True:
        clock.tick(FPS)

        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        # Capture key inputs and mouse position
        keys = pygame.key.get_pressed()
        mouse_pos = pygame.mouse.get_pos()

        # Update player and enemies
        player.update(keys, mouse_pos)
        minions.update(player)
        
        if minion1.health <= 0:
            if minion1.choice == 1:
                slime += 1
                minion1.health = 1
            else:
                bones += 1
                minion1.health = 1
        elif minion2.health <= 0:
            if minion2.choice == 1:
                slime += 1
                minion2.health = 1
            else:
                bones += 1
                minion2.health = 1
            

        # Check if all enemies are defeated
        if len(minions) == 0 and door is None:
            door = True  # Door appears when all minions are defeated
        
        if not screen_bounds.contains(player.rect):
            player.rect.clamp_ip(screen_bounds)

        # Player interaction with the door
        if door and player.rect.colliderect(door_rect):
            # Placeholder transition to boss room
            print("Entering boss room...")
            temp_screen(player)
            return
            
        # Drawing
        screen.blit(bg, (0,0))
        screen.blit(player.image, player.rect)
        minions.draw(screen)
        
        # Drawing instructions
        instructions_text = game_font.render("w, a, s, d : Move | Space to attack", True, BLACK)
        screen.blit(instructions_text, (SCREEN_WIDTH // 2 - instructions_text.get_width() // 2, SCREEN_HEIGHT - 50))

        # Draw the door if it appears
        if door:
            pygame.draw.rect(screen, (150, 75, 0), door_rect)  # Placeholder for the door

        draw_inventory()
        pygame.display.flip()

        # Check for game over
        if player.health <= 0:
            pygame.time.delay(1000)
            choice = game_over_screen()

# Game over screen
def game_over_screen():
    bg = pygame.image.load('./img/bg/game_over.png')
    bg = pygame.transform.scale(bg, (1280, 720))
    while True:
        screen.fill((0, 0, 0))  # Black background
        screen.blit(bg, (0,0))


        # Render "Game Over" text
        game_over_text = game_font.render("Game Over", True, WHITE)
        screen.blit(game_over_text, (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, SCREEN_HEIGHT // 3))

        # Render buttons: Respawn and Quit
        quit_button = pygame.Rect(SCREEN_WIDTH // 3 - 60, SCREEN_HEIGHT // 2 + 125, 200, 75)

        quit_text = game_font.render("Quit", True, WHITE)

        screen.blit(quit_text, (quit_button.x + 70, quit_button.y + 5))

        # Event handling for button clicks
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                if quit_button.collidepoint(mouse_pos):
                    pygame.quit()
                    sys.exit()

        pygame.display.update()

def draw_inventory():
    # Render the inventory text showing the amounts of gold, bones, and slime
    inventory_text = game_font.render(f"Gold: {gold}  Bones: {bones}  Slime: {slime}", True, WHITE)
    screen.blit(inventory_text, (SCREEN_WIDTH - inventory_text.get_width() - 20, 20))  # Positioned at top-right

# Main game loop
def main_game_loop():
    # Initialize player with a base state, defaulting to character choice 1
    initial_player_position = (SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)
    player = Character(initial_player_position, 1, "Not Dungeon")  # Default character choice is 1

    # Show introduction screen first
    choice = introduction_screen()

    if choice == "new_game":
        player = Character(initial_player_position, "Not Dungeon")
    elif choice == "load_game":
        game_state = load_game()
        if game_state:
            # Initialize player based on saved game state
            player.character_choice = game_state.character_choice
            player.gold = game_state.gold
            player.bones = game_state.bones
            player.slime = game_state.slime
            player.bag_count = game_state.bag_count
            player.armor_upgraded = game_state.armor_upgraded

    while True:  # Main game loop
        # Event handling for game quit
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                save_game(player)  # Save game state before quitting
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                print(pygame.key)
                if pygame.key == K_ESCAPE:
                    pause_menu(player)

        selected_location = level_selection_screen(player)

        if selected_location == "Guild":
            guild_screen(player)
        elif selected_location == "Dungeon":
            player.location = "Dungeon"
            dungeon_screen(player)
            

# Start the game
main_game_loop()
