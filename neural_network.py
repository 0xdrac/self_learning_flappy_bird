import numpy as np
import pickle
import random
from config import *

def sigmoid(x):
    """Sigmoid activation function"""
    # Clip x to prevent overflow
    x = np.clip(x, -500, 500)
    return 1 / (1 + np.exp(-x))

def relu(x):
    """ReLU activation function"""
    return np.maximum(0, x)

class NeuralNetwork:
    def __init__(self, input_nodes=INPUT_NODES, hidden_nodes=HIDDEN_NODES, output_nodes=OUTPUT_NODES):
        self.input_nodes = input_nodes
        self.hidden_nodes = hidden_nodes
        self.output_nodes = output_nodes
        
        # Initialize weights with small random values
        self.weights_input_hidden = np.random.uniform(-1, 1, (self.input_nodes, self.hidden_nodes))
        self.weights_hidden_output = np.random.uniform(-1, 1, (self.hidden_nodes, self.output_nodes))
        
        # Initialize biases
        self.bias_hidden = np.random.uniform(-1, 1, (1, self.hidden_nodes))
        self.bias_output = np.random.uniform(-1, 1, (1, self.output_nodes))
    
    def feedforward(self, inputs):
        """Forward propagation through the network"""
        # Ensure inputs is a column vector
        inputs = np.array(inputs).reshape(1, -1)
        
        # Input to hidden layer
        hidden_inputs = np.dot(inputs, self.weights_input_hidden) + self.bias_hidden
        hidden_outputs = sigmoid(hidden_inputs)
        
        # Hidden to output layer
        final_inputs = np.dot(hidden_outputs, self.weights_hidden_output) + self.bias_output
        final_outputs = sigmoid(final_inputs)
        
        return final_outputs[0][0]  # Return single output value
    
    def predict(self, inputs):
        """Make a prediction (jump or not)"""
        output = self.feedforward(inputs)
        return output > 0.5  # Jump if output > 0.5
    
    def copy(self):
        """Create a copy of this neural network"""
        new_nn = NeuralNetwork(self.input_nodes, self.hidden_nodes, self.output_nodes)
        new_nn.weights_input_hidden = self.weights_input_hidden.copy()
        new_nn.weights_hidden_output = self.weights_hidden_output.copy()
        new_nn.bias_hidden = self.bias_hidden.copy()
        new_nn.bias_output = self.bias_output.copy()
        return new_nn
    
    def mutate(self, mutation_rate=MUTATION_RATE, mutation_strength=MUTATION_STRENGTH):
        """Apply random mutations to the network"""
        # Mutate weights_input_hidden
        mask = np.random.random(self.weights_input_hidden.shape) < mutation_rate
        mutation = np.random.uniform(-mutation_strength, mutation_strength, self.weights_input_hidden.shape)
        self.weights_input_hidden += mask * mutation
        
        # Mutate weights_hidden_output
        mask = np.random.random(self.weights_hidden_output.shape) < mutation_rate
        mutation = np.random.uniform(-mutation_strength, mutation_strength, self.weights_hidden_output.shape)
        self.weights_hidden_output += mask * mutation
        
        # Mutate bias_hidden
        mask = np.random.random(self.bias_hidden.shape) < mutation_rate
        mutation = np.random.uniform(-mutation_strength, mutation_strength, self.bias_hidden.shape)
        self.bias_hidden += mask * mutation
        
        # Mutate bias_output
        mask = np.random.random(self.bias_output.shape) < mutation_rate
        mutation = np.random.uniform(-mutation_strength, mutation_strength, self.bias_output.shape)
        self.bias_output += mask * mutation
    
    def crossover(self, partner):
        """Create a child neural network by combining with partner"""
        child = NeuralNetwork(self.input_nodes, self.hidden_nodes, self.output_nodes)
        
        # Random crossover for weights_input_hidden
        mask = np.random.random(self.weights_input_hidden.shape) < 0.5
        child.weights_input_hidden = np.where(mask, self.weights_input_hidden, partner.weights_input_hidden)
        
        # Random crossover for weights_hidden_output
        mask = np.random.random(self.weights_hidden_output.shape) < 0.5
        child.weights_hidden_output = np.where(mask, self.weights_hidden_output, partner.weights_hidden_output)
        
        # Random crossover for biases
        mask = np.random.random(self.bias_hidden.shape) < 0.5
        child.bias_hidden = np.where(mask, self.bias_hidden, partner.bias_hidden)
        
        mask = np.random.random(self.bias_output.shape) < 0.5
        child.bias_output = np.where(mask, self.bias_output, partner.bias_output)
        
        return child
    
    def save(self, filename):
        """Save the neural network to a file"""
        data = {
            'input_nodes': self.input_nodes,
            'hidden_nodes': self.hidden_nodes,
            'output_nodes': self.output_nodes,
            'weights_input_hidden': self.weights_input_hidden,
            'weights_hidden_output': self.weights_hidden_output,
            'bias_hidden': self.bias_hidden,
            'bias_output': self.bias_output
        }
        with open(filename, 'wb') as f:
            pickle.dump(data, f)
    
    @staticmethod
    def load(filename):
        """Load a neural network from a file"""
        with open(filename, 'rb') as f:
            data = pickle.load(f)
        
        nn = NeuralNetwork(data['input_nodes'], data['hidden_nodes'], data['output_nodes'])
        nn.weights_input_hidden = data['weights_input_hidden']
        nn.weights_hidden_output = data['weights_hidden_output']
        nn.bias_hidden = data['bias_hidden']
        nn.bias_output = data['bias_output']
        return nn

class AIBird:
    """Bird controlled by neural network"""
    def __init__(self, x, y, brain=None):
        self.x = x
        self.y = y
        self.velocity = 0
        self.width = BIRD_WIDTH
        self.height = BIRD_HEIGHT
        self.alive = True
        self.score = 0
        self.fitness = 0
        self.rect = pygame.Rect(x, y, self.width, self.height)
        
        # Second chance mechanism
        self.has_second_chance = True
        self.is_second_attempt = False
        self.score_multiplier = 1
        
        # Neural network brain
        if brain is None:
            self.brain = NeuralNetwork()
        else:
            self.brain = brain
    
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
    
    def think(self, pipes):
        """Use neural network to decide whether to jump"""
        if not self.alive:
            return
        
        # Get closest pipe
        closest_pipe = None
        min_distance = float('inf')
        
        for pipe in pipes:
            if pipe.x + pipe.width > self.x:  # Pipe is ahead of bird
                distance = pipe.x - self.x
                if distance < min_distance:
                    min_distance = distance
                    closest_pipe = pipe
        
        if closest_pipe is None:
            return
        
        # Prepare inputs for neural network
        inputs = [
            self.y / SCREEN_HEIGHT,  # Bird Y position (normalized)
            self.velocity / 10,  # Bird velocity (normalized)
            (closest_pipe.x - self.x) / SCREEN_WIDTH,  # Distance to pipe (normalized)
            closest_pipe.top_height / SCREEN_HEIGHT,  # Top pipe height (normalized)
            (closest_pipe.bottom_y) / SCREEN_HEIGHT,  # Bottom pipe Y position (normalized)
        ]
        
        # Make decision
        if self.brain.predict(inputs):
            self.jump()
    
    def draw(self, screen, color=YELLOW):
        if self.alive:
            # Use different color for second attempt birds
            if self.is_second_attempt:
                # Make second attempt birds more visible (brighter/different color)
                if color == YELLOW:
                    color = (255, 165, 0)  # Orange for second attempt
                else:
                    # Make other colors brighter for second attempt
                    color = tuple(min(255, c + 50) for c in color)
            
            pygame.draw.rect(screen, color, self.rect)
            
            # Draw a simple eye
            eye_x = self.x + self.width - 8
            eye_y = self.y + 8
            pygame.draw.circle(screen, BLACK, (eye_x, eye_y), 3)
            
            # Draw a small indicator for second attempt birds
            if self.is_second_attempt:
                # Draw a small "2" indicator
                font = pygame.font.Font(None, 16)
                text = font.render("2x", True, WHITE)
                screen.blit(text, (self.x - 5, self.y - 15))
    
    def respawn_for_second_chance(self):
        """Respawn the bird for its second attempt"""
        if self.has_second_chance and not self.is_second_attempt:
            self.alive = True
            self.y = SCREEN_HEIGHT // 2
            self.velocity = 0
            self.rect.y = self.y
            self.is_second_attempt = True
            self.score_multiplier = 2  # Double score for second attempt
            self.has_second_chance = False  # No more second chances
            return True
        return False
    
    def calculate_fitness(self):
        """Calculate fitness based on score and survival time"""
        # Apply score multiplier for second attempt
        effective_score = self.score * self.score_multiplier
        self.fitness = effective_score * 100 + self.y  # Reward score more than just surviving
