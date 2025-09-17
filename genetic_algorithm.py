import numpy as np
import random
from neural_network import NeuralNetwork, AIBird
from config import *

class GeneticAlgorithm:
    def __init__(self, population_size=POPULATION_SIZE):
        self.population_size = population_size
        self.generation = 0
        self.population = []
        self.best_fitness = 0
        self.best_score = 0
        self.average_fitness = 0
        self.best_bird = None
        self.fitness_history = []
        self.score_history = []
        
        # Create initial population
        self.create_population()
    
    def create_population(self):
        """Create initial population of AI birds"""
        self.population = []
        for _ in range(self.population_size):
            bird = AIBird(100, SCREEN_HEIGHT // 2)
            self.population.append(bird)
    
    def evaluate_fitness(self):
        """Calculate fitness for all birds and update statistics"""
        total_fitness = 0
        max_fitness = 0
        max_score = 0
        best_bird = None
        
        for bird in self.population:
            # Calculate fitness based on score and survival time
            bird.fitness = bird.score * 100
            if bird.alive:
                bird.fitness += 50  # Bonus for staying alive
            
            total_fitness += bird.fitness
            
            if bird.fitness > max_fitness:
                max_fitness = bird.fitness
                best_bird = bird
            
            if bird.score > max_score:
                max_score = bird.score
        
        self.average_fitness = total_fitness / self.population_size if self.population_size > 0 else 0
        self.best_fitness = max_fitness
        self.best_score = max_score
        self.best_bird = best_bird
        
        # Record history
        self.fitness_history.append(self.average_fitness)
        self.score_history.append(self.best_score)
    
    def selection(self):
        """Select parents for reproduction using tournament selection"""
        tournament_size = 5
        
        def tournament():
            contestants = random.sample(self.population, min(tournament_size, len(self.population)))
            return max(contestants, key=lambda bird: bird.fitness)
        
        return tournament()
    
    def natural_selection(self):
        """Create new generation through selection, crossover, and mutation"""
        self.evaluate_fitness()
        
        # Sort population by fitness (best first)
        self.population.sort(key=lambda bird: bird.fitness, reverse=True)
        
        new_population = []
        
        # Keep the best performing birds (elitism)
        elite_count = max(1, int(self.population_size * ELITE_PERCENTAGE))
        for i in range(elite_count):
            if i < len(self.population):
                elite_bird = AIBird(100, SCREEN_HEIGHT // 2, self.population[i].brain.copy())
                new_population.append(elite_bird)
        
        # Fill the rest of the population with offspring
        while len(new_population) < self.population_size:
            # Select two parents
            parent1 = self.selection()
            parent2 = self.selection()
            
            # Create child through crossover
            child_brain = parent1.brain.crossover(parent2.brain)
            
            # Mutate the child
            child_brain.mutate()
            
            # Create new bird with the evolved brain
            child_bird = AIBird(100, SCREEN_HEIGHT // 2, child_brain)
            new_population.append(child_bird)
        
        self.population = new_population
        self.generation += 1
    
    def is_generation_extinct(self):
        """Check if all birds in current generation are dead and have no second chances"""
        for bird in self.population:
            if bird.alive or bird.has_second_chance:
                return False
        return True
    
    def get_best_bird(self):
        """Get the bird with the highest fitness"""
        if not self.population:
            return None
        return max(self.population, key=lambda bird: bird.fitness)
    
    def get_alive_count(self):
        """Get number of birds still alive"""
        return sum(1 for bird in self.population if bird.alive)
    
    def save_best_model(self, filename):
        """Save the best performing neural network"""
        if self.best_bird and self.best_bird.brain:
            self.best_bird.brain.save(filename)
            print(f"Best model saved to {filename} (Score: {self.best_score}, Fitness: {self.best_fitness:.2f})")
    
    def load_population_from_model(self, filename):
        """Create new population based on a saved model"""
        try:
            best_brain = NeuralNetwork.load(filename)
            self.population = []
            
            # Create some birds with the loaded brain (with slight mutations)
            for i in range(self.population_size):
                if i < self.population_size // 4:  # 25% exact copies
                    brain = best_brain.copy()
                else:  # 75% mutated versions
                    brain = best_brain.copy()
                    brain.mutate(mutation_rate=0.2, mutation_strength=0.3)
                
                bird = AIBird(100, SCREEN_HEIGHT // 2, brain)
                self.population.append(bird)
            
            print(f"Population loaded from {filename}")
            return True
        except FileNotFoundError:
            print(f"Model file {filename} not found")
            return False
    
    def get_statistics(self):
        """Get current training statistics"""
        alive_count = self.get_alive_count()
        return {
            'generation': self.generation,
            'alive_count': alive_count,
            'population_size': self.population_size,
            'best_score': self.best_score,
            'best_fitness': self.best_fitness,
            'average_fitness': self.average_fitness,
            'fitness_history': self.fitness_history,
            'score_history': self.score_history
        }
    
    def print_generation_summary(self):
        """Print summary of the completed generation"""
        print(f"Generation {self.generation - 1} Summary:")
        print(f"  Best Score: {self.best_score}")
        print(f"  Best Fitness: {self.best_fitness:.2f}")
        print(f"  Average Fitness: {self.average_fitness:.2f}")
        print(f"  Population Size: {self.population_size}")
        print("-" * 40)

def create_training_population():
    """Create and return a new genetic algorithm instance"""
    return GeneticAlgorithm(POPULATION_SIZE)