~~~~~~~~~~~~~~~Milestone 3~~~~~~~~~~~~~~~~~
Items developed:
    story pathing
        start by walking to guild, then interact with guild receptionist, then enter the dungeon
    player
        finished attacking logic
        finished inventory
        updated health modifiers for specific classes
            melee class gets much more health compared to the ranged classes
    inventory
        player can collect loot from enemies when encountering within the dungeon
            currently enemies do not drop loot
        guild vendor sells bag upgrades for more inventory space
            also sells armor upgrade for gold
            guild vendor buys loot from dungeon for gold
    armor
        upgrades purchased from vendor (currently just a flag)
        one time purchase
    dungeon
        single floor implemented ( should be simple to add more floors )
    saving
        introduced save mechanic
        the save logic should work (using basic pickle save mechanics) but is not incorperated properly into the game due to the pause menu not functioning

I wanted a fully functioning dungeon at this point; however, for some reason I couldn't figure out the
damage interaction between the player and the minion. It seems a bit convoluted and my current classes have
created a bit of a recursion issue (i think) where I am passing the player object into the minion class in order
to deal with damage logic, but also passing the minion list to the player so that the collision detection occurs
as well as the damage detection, and something there is not working properly.
I do have a much overhauled version of this game when compared to milestone 2, and feel as if the damage interaction
is the only thing holding me back from providing a finished game.

ToDo:
    minions
        minions do not currently take damage
        minions need to drop loot upon defeat
        I ran out of time trying to implement minion damage
    text interaction
        Would like to introduce cutscenes for receptionist
        some sort of text based speech for the receptionist
    skeleton boss fight
        everything mechanic wise
        fixing the sprite sheet to be used with my sprite clipping logic
        dedicated bone weapon from boss depending on your class choice
    player health bar
    armor
        add sprite changes to reflect purchased armor
    PROJECTILES
        currently the mage and ranger classes do not attack properly, and I have not found which mage projectiles 
        i would like to use
    pause menu
        currently the pause menu does not appear, thus I cannot save the current state of the player's inventory
    save functionality
        I want to have a working save system for the final product
    images
        guild needs background elements
        redo game introduction screen to match dungeon/guild aesthetic
        redo game-over screen to match aesthetic
        custom necromancer boss fight room
        multiple floor designs for basic dungeon rooms

~~~~~~~~~~~~~~~Milestone 2~~~~~~~~~~~~~~~~~
Items developed:
    slime enemy
        full functionality is implemented (i.e damage, death animation, movement, sprite animation)
        was unable to create the slime trail, possibly for milestone 3 / final product
    skeleton enemy
        full functionality is implemented (i.e damage, death animation, movement, sprite animation)
        was unable to implement skeleton throw attack, possibly for milestone 3
    player
        nearly full functionality 
            could not get attack animation working properly
    boss skeleton
        did not have time to fix spritesheet, however generic class is implemented for the boss
    game has character selection screen
    game has death screen that allows the respawn of the player
    game has initial implementation of save-state functionality
    game has two weapon tiers (currently just images)
        this will later be used for character inventory
        and to manage damage calculations
    current spritesheets for the player allow for level up process
        character will change color when adequately leveled
    enemies and player have collision detection
    enemies will track player and deal damage within a specified range of the player 

ToDo:
    find/make background
        implement movement for the background
            I want to keep the player in the center of the screen, and have the enemies and background move based on character input
    implement guild stage
        find/make guild receptionist sprite
        create vendor logic
        make background
            will most likely not use sprites for NPC's around the guild, rather they will be built in to the background
    implement "questline"
    implement boss stage
        finish boss logic
        fix spritesheet for boss
        find/make boss background
        the boss will be the skeleton boss mentioned in the slides, it relies on time to defeat
        make boss capable of spawning minion skeletons
    implement reward system for boss completion
    implement level up system
    update character select screen
    create title screen
    create inventory
    update death screen
