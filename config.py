# Configuration file for Flappy Bird AI
import pygame

# Display settings
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)

# Game settings
GRAVITY = 0.5
JUMP_STRENGTH = -8
PIPE_WIDTH = 80
PIPE_GAP = 200
PIPE_SPEED = 3
PIPE_SPAWN_RATE = 90  # frames between pipe spawns

# Bird settings
BIRD_WIDTH = 30
BIRD_HEIGHT = 30

# Neural Network settings
POPULATION_SIZE = 100
INPUT_NODES = 5  # bird_y, bird_velocity, closest_pipe_x, top_pipe_y, bottom_pipe_y
HIDDEN_NODES = 8
OUTPUT_NODES = 1  # jump or not

# Genetic Algorithm settings
MUTATION_RATE = 0.1
MUTATION_STRENGTH = 0.5
ELITE_PERCENTAGE = 0.1  # Top 10% survive to next generation

# Training settings
MAX_GENERATIONS = 1000
SHOW_BEST_ONLY = False  # Set to True to only show the best bird
SAVE_BEST_EVERY = 10  # Save best model every N generations