# Flappy Bird AI with Neural Networks

This project implements a Flappy Bird game where AI-controlled birds learn to play using neural networks and genetic algorithms. The birds evolve over generations to get better at navigating through the pipes.

## Features

- **Neural Network**: Each bird has a simple feedforward neural network brain
- **Genetic Algorithm**: Birds evolve using selection, crossover, and mutation
- **Second Chance Mechanism**: Birds get a second attempt with double score potential
- **Real-time Training**: Watch the AI learn in real-time
- **Model Persistence**: Save and load the best performing models
- **Interactive Controls**: Pause, reset, and toggle views during training

## Requirements

- Python 3.7+
- pygame
- numpy
- matplotlib (optional, for future plotting features)

## Installation

1. Clone or download the project files
2. Install the required packages:
   ```bash
   pip install pygame numpy matplotlib
   ```

## How to Run

Navigate to the project directory and run:
```bash
python main.py
```

## Controls

- **ESC**: Quit the application
- **SPACE**: Pause/Resume training
- **S**: Toggle between showing all birds or just the best bird
- **R**: Reset training and start from generation 1
- **L**: Load the latest saved model to continue training

## How It Works

### Neural Network
Each bird has a neural network with:
- **5 input nodes**: bird Y position, bird velocity, distance to next pipe, top pipe height, bottom pipe Y position
- **8 hidden nodes**: Process the inputs
- **1 output node**: Decision to jump (>0.5) or not jump (≤0.5)

### Genetic Algorithm
1. **Initial Population**: 100 birds with random neural networks
2. **Fitness Evaluation**: Based on score (pipes passed) and survival time
3. **Selection**: Tournament selection chooses parents
4. **Crossover**: Combine two parent networks to create offspring
5. **Mutation**: Random changes to network weights and biases
6. **Elitism**: Top 10% of birds survive to the next generation

### Second Chance Mechanism
- Each bird gets one second chance when it first crashes
- On the second attempt, the bird respawns at the center of the screen
- Birds on their second attempt earn **double score** for each pipe they pass
- Second attempt birds are shown in orange and marked with "2x"
- This encourages the AI to learn recovery and risk-taking strategies

### Training Process
- Birds attempt to fly through pipes
- When a bird crashes, it can use its second chance for double rewards
- When all birds die (and have used their second chances), the generation ends
- Fitness is calculated and a new generation is created
- Best models are automatically saved every 10 generations

## Configuration

You can modify training parameters in `config.py`:

- `POPULATION_SIZE`: Number of birds per generation (default: 100)
- `MUTATION_RATE`: Probability of mutation (default: 0.1)
- `MUTATION_STRENGTH`: Strength of mutations (default: 0.5)
- `ELITE_PERCENTAGE`: Percentage of top birds that survive (default: 0.1)
- `FPS`: Game speed (default: 60)

## File Structure

- `main.py`: Main game loop and UI
- `game_objects.py`: Bird, Pipe, and Game classes
- `neural_network.py`: Neural network implementation and AI bird
- `genetic_algorithm.py`: Genetic algorithm for evolution
- `config.py`: Configuration parameters
- `models/`: Directory for saved neural network models

## Expected Results

- **Early Generations (1-10)**: Birds fly randomly and usually crash quickly
- **Learning Phase (10-50)**: Birds start to understand basic flying
- **Improvement (50-100+)**: Birds become better at avoiding pipes
- **Mastery (100+)**: Some birds may achieve high scores consistently

## Tips for Better Training

1. **Patience**: Good results typically appear after 20-50 generations
2. **Population Size**: Larger populations evolve slower but more thoroughly
3. **Mutation Rate**: Lower rates for fine-tuning, higher for exploration
4. **Save Models**: Use 'L' to load previously trained models and continue training
5. **Observe**: Use 'S' to focus on the best bird's performance

## Troubleshooting

- **Slow Performance**: Reduce FPS or population size in `config.py`
- **No Improvement**: Try increasing mutation rate or resetting training
- **Crashes**: Make sure all dependencies are installed correctly

Enjoy watching your AI birds learn to fly! 🐦🧠