import pygame
import sys
import os
from game_objects import Game, Pipe
from genetic_algorithm import GeneticAlgorithm
from neural_network import AIBird
from config import *

class FlappyBirdAI:
    def __init__(self):
        self.game = Game()
        self.genetic_algorithm = GeneticAlgorithm()
        self.running = True
        self.paused = False
        self.frame_count = 0
        
        # Create models directory
        os.makedirs("models", exist_ok=True)
    
    def update(self):
        """Update game state"""
        if self.paused:
            return
        
        # Update pipes
        self.game.spawn_pipe()
        self.game.update_pipes()
        
        # Let AI birds think and make decisions
        for bird in self.genetic_algorithm.population:
            bird.think(self.game.pipes)
            bird.update()
        
        # Check collisions
        self.game.check_collisions(self.genetic_algorithm.population)
        
        # Handle second chances for dead birds
        for bird in self.genetic_algorithm.population:
            if not bird.alive and bird.respawn_for_second_chance():
                # Bird gets a second chance - it's now alive again
                pass
        
        # Check if generation is extinct (no more birds alive and no more second chances)
        if self.genetic_algorithm.is_generation_extinct():
            self.next_generation()
        
        self.frame_count += 1
    
    def next_generation(self):
        """Move to next generation"""
        # Print generation summary
        self.genetic_algorithm.print_generation_summary()
        
        # Save best model periodically
        if self.genetic_algorithm.generation % SAVE_BEST_EVERY == 0:
            filename = f"models/best_gen_{self.genetic_algorithm.generation}.pkl"
            self.genetic_algorithm.save_best_model(filename)
        
        # Create next generation
        self.genetic_algorithm.natural_selection()
        
        # Reset game state
        self.game.pipes = []
        self.game.pipe_timer = 0
        self.game.generation = self.genetic_algorithm.generation
        self.frame_count = 0
    
    def handle_events(self):
        """Handle pygame events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_SPACE:
                    self.paused = not self.paused
                elif event.key == pygame.K_s:
                    # Toggle show best only
                    global SHOW_BEST_ONLY
                    SHOW_BEST_ONLY = not SHOW_BEST_ONLY
                    print(f"Show best only: {SHOW_BEST_ONLY}")
                elif event.key == pygame.K_r:
                    # Reset and start over
                    self.genetic_algorithm = GeneticAlgorithm()
                    self.game.pipes = []
                    self.game.pipe_timer = 0
                    print("Game reset!")
                elif event.key == pygame.K_l:
                    # Load best model
                    try:
                        # Find latest model file
                        model_files = [f for f in os.listdir("models") if f.endswith(".pkl")]
                        if model_files:
                            latest_model = sorted(model_files)[-1]
                            if self.genetic_algorithm.load_population_from_model(f"models/{latest_model}"):
                                self.game.pipes = []
                                self.game.pipe_timer = 0
                        else:
                            print("No model files found!")
                    except Exception as e:
                        print(f"Error loading model: {e}")
    
    def draw(self):
        """Draw everything to screen"""
        self.game.draw(self.genetic_algorithm.population)
        
        # Draw additional info
        stats = self.genetic_algorithm.get_statistics()
        
        # Count second attempt birds
        second_attempt_count = sum(1 for bird in self.genetic_algorithm.population if bird.is_second_attempt and bird.alive)
        birds_with_chances = sum(1 for bird in self.genetic_algorithm.population if bird.has_second_chance)
        
        info_texts = [
            f"Generation: {stats['generation']}",
            f"Alive: {stats['alive_count']}/{stats['population_size']}",
            f"Second Attempts: {second_attempt_count}",
            f"Second Chances Left: {birds_with_chances}",
            f"Best Score: {stats['best_score']}",
            f"Avg Fitness: {stats['average_fitness']:.1f}",
        ]
        
        if self.paused:
            info_texts.append("PAUSED - Press SPACE to continue")
        
        y_offset = 10
        for text in info_texts:
            text_surface = self.game.font.render(text, True, WHITE)
            self.game.screen.blit(text_surface, (10, y_offset))
            y_offset += 30
        
        # Draw controls
        controls = [
            "Controls:",
            "ESC - Quit",
            "SPACE - Pause/Resume",
            "S - Toggle best bird only",
            "R - Reset training",
            "L - Load best model"
        ]
        
        small_font = pygame.font.Font(None, 24)
        y_offset = SCREEN_HEIGHT - len(controls) * 25 - 10
        for text in controls:
            text_surface = small_font.render(text, True, WHITE)
            self.game.screen.blit(text_surface, (SCREEN_WIDTH - 200, y_offset))
            y_offset += 25
        
        pygame.display.flip()
    
    def run(self):
        """Main game loop"""
        print("Starting Flappy Bird AI Training!")
        print("Controls:")
        print("  ESC - Quit")
        print("  SPACE - Pause/Resume")
        print("  S - Toggle best bird only view")
        print("  R - Reset training")
        print("  L - Load best model")
        print("-" * 40)
        
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.game.clock.tick(FPS)
        
        # Save final best model
        self.genetic_algorithm.save_best_model("models/final_best.pkl")
        pygame.quit()
        sys.exit()

def main():
    """Entry point"""
    try:
        game = FlappyBirdAI()
        game.run()
    except KeyboardInterrupt:
        print("\\nTraining interrupted by user")
        pygame.quit()
        sys.exit()
    except Exception as e:
        print(f"Error: {e}")
        pygame.quit()
        sys.exit(1)

if __name__ == "__main__":
    main()