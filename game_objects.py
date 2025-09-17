import pygame
import random
from config import *

class Bird:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.velocity = 0
        self.width = BIRD_WIDTH
        self.height = BIRD_HEIGHT
        self.alive = True
        self.score = 0
        self.fitness = 0
        self.rect = pygame.Rect(x, y, self.width, self.height)
        
    def update(self):
        if not self.alive:
            return
            
        # Apply gravity
        self.velocity += GRAVITY
        self.y += self.velocity
        
        # Update rect for collision detection
        self.rect.y = self.y
        
        # Check if bird hits ground or ceiling
        if self.y > SCREEN_HEIGHT - self.height or self.y < 0:
            self.alive = False
    
    def jump(self):
        if self.alive:
            self.velocity = JUMP_STRENGTH
    
    def draw(self, screen, color=YELLOW):
        if self.alive:
            pygame.draw.rect(screen, color, self.rect)
            # Draw a simple eye
            eye_x = self.x + self.width - 8
            eye_y = self.y + 8
            pygame.draw.circle(screen, BLACK, (eye_x, eye_y), 3)

class Pipe:
    def __init__(self, x):
        self.x = x
        self.width = PIPE_WIDTH
        
        # Random gap position
        gap_y = random.randint(100, SCREEN_HEIGHT - PIPE_GAP - 100)
        
        # Top pipe
        self.top_height = gap_y
        self.top_rect = pygame.Rect(x, 0, self.width, self.top_height)
        
        # Bottom pipe
        self.bottom_y = gap_y + PIPE_GAP
        self.bottom_height = SCREEN_HEIGHT - self.bottom_y
        self.bottom_rect = pygame.Rect(x, self.bottom_y, self.width, self.bottom_height)
        
        self.passed = False
    
    def update(self):
        self.x -= PIPE_SPEED
        self.top_rect.x = self.x
        self.bottom_rect.x = self.x
    
    def draw(self, screen):
        pygame.draw.rect(screen, GREEN, self.top_rect)
        pygame.draw.rect(screen, GREEN, self.bottom_rect)
    
    def collides_with(self, bird):
        return bird.rect.colliderect(self.top_rect) or bird.rect.colliderect(self.bottom_rect)
    
    def is_offscreen(self):
        return self.x + self.width < 0
    
    def get_gap_center(self):
        return self.top_height + PIPE_GAP // 2

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Flappy Bird AI")
        self.clock = pygame.time.Clock()
        self.pipes = []
        self.pipe_timer = 0
        self.generation = 1
        self.font = pygame.font.Font(None, 36)
        
    def spawn_pipe(self):
        if self.pipe_timer <= 0:
            self.pipes.append(Pipe(SCREEN_WIDTH))
            self.pipe_timer = PIPE_SPAWN_RATE
        self.pipe_timer -= 1
    
    def update_pipes(self):
        for pipe in self.pipes[:]:
            pipe.update()
            if pipe.is_offscreen():
                self.pipes.remove(pipe)
    
    def check_collisions(self, birds):
        for bird in birds:
            if not bird.alive:
                continue
                
            for pipe in self.pipes:
                if pipe.collides_with(bird):
                    bird.alive = False
                elif not pipe.passed and bird.x > pipe.x + pipe.width:
                    if not pipe.passed:
                        # Apply score multiplier for second attempt
                        score_gain = 1 * bird.score_multiplier
                        bird.score += score_gain
                        pipe.passed = True
    
    def get_closest_pipe(self, bird_x):
        """Get the closest pipe ahead of the bird"""
        closest_pipe = None
        min_distance = float('inf')
        
        for pipe in self.pipes:
            if pipe.x + pipe.width > bird_x:  # Pipe is ahead of bird
                distance = pipe.x - bird_x
                if distance < min_distance:
                    min_distance = distance
                    closest_pipe = pipe
        
        return closest_pipe
    
    def draw_info(self, birds, generation):
        alive_count = sum(1 for bird in birds if bird.alive)
        best_score = max(bird.score for bird in birds) if birds else 0
        
        info_texts = [
            f"Generation: {generation}",
            f"Alive: {alive_count}/{len(birds)}",
            f"Best Score: {best_score}",
        ]
        
        y_offset = 10
        for text in info_texts:
            text_surface = self.font.render(text, True, WHITE)
            self.screen.blit(text_surface, (10, y_offset))
            y_offset += 30
    
    def draw(self, birds):
        self.screen.fill(BLUE)  # Sky background
        
        # Draw pipes
        for pipe in self.pipes:
            pipe.draw(self.screen)
        
        # Draw birds
        if SHOW_BEST_ONLY and birds:
            # Only draw the best bird (highest score)
            best_bird = max(birds, key=lambda b: b.score if b.alive else -1)
            best_bird.draw(self.screen, RED if best_bird.alive else WHITE)
        else:
            # Draw all birds
            for bird in birds:
                color = YELLOW if bird.alive else WHITE
                bird.draw(self.screen, color)
        
        # Draw info
        self.draw_info(birds, self.generation)
        
        pygame.display.flip()
    
    def is_running(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                elif event.key == pygame.K_s:
                    # Toggle show best only
                    global SHOW_BEST_ONLY
                    SHOW_BEST_ONLY = not SHOW_BEST_ONLY
        return True