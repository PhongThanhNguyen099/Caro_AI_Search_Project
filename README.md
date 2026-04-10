# Caro AI Search Project

A sophisticated AI-powered Gomoku (Caro) game implementation featuring advanced search algorithms, strategic heuristics, and multiple game interfaces.

## Overview

This project implements a competitive Gomoku/Caro AI player using the Alpha-Beta minimax algorithm with sophisticated heuristic evaluation. The system supports multiple play modes including interactive console, graphical UI, and headless AI evaluation.

### Key Features

- **Alpha-Beta Minimax Solver**: Efficient game tree search with configurable depth levels (Easy=1, Medium=2, Hard=3)
- **Heuristic Evaluation**: Strategic position assessment with pattern recognition (five-in-a-row, open fours, blocked formations)
- **Multiple Interfaces**: Console mode, GUI with Pygame, and headless evaluation
- **AI Agents**: Configurable AI player and random baseline agent
- **Comprehensive Statistics**: Detailed move metrics including nodes visited, search depth, and decision time
- **Match Evaluation**: Battle multiple AI levels or test against random strategies

## Quick Start

### Interactive Menu (Default)

```bash
python3 Caro_AI_Search_Project/src/main.py
```

### Graphical User Interface

```bash
python3 Caro_AI_Search_Project/src/main.py gui
```

### Console: Human vs AI

```bash
python3 Caro_AI_Search_Project/src/main.py console --depth 2 --size 15
```

Options:

- `--depth`: Search depth level (1-3)
- `--size`: Board size, default 15

## Evaluation & Benchmarking

### AI vs Random Agent

Runs matches between AI and random agent (default: 10 matches with balanced first-move advantage):

```bash
python3 Caro_AI_Search_Project/src/main.py eval-random --depth 2 --matches 10 --size 15
```

### Level vs Level Comparison

Compares two AI difficulty levels (default: 10 matches with alternating first-move):

```bash
python3 Caro_AI_Search_Project/src/main.py eval-levels --depth1 1 --depth2 2 --matches 10 --size 15
```

**Output**: Detailed per-game results ("Win" / "Loss" / "Draw") with aggregated metrics per side:

- `elapsed_ms`: Total decision time
- `nodes_visited`: Game tree nodes explored
- `candidate_moves`: Valid moves considered
- `search_depth`: Maximum search depth reached

## Architecture

### Core Components

| Module            | Purpose                                             |
| ----------------- | --------------------------------------------------- |
| **engine.py**     | Game board logic, move validation, win detection    |
| **solver.py**     | Alpha-Beta minimax algorithm with search statistics |
| **heuristic.py**  | Position evaluation and pattern scoring             |
| **agents.py**     | AI agent and random baseline with move statistics   |
| **arena.py**      | Headless game simulation and match tracking         |
| **evaluation.py** | Match orchestration and aggregated reporting        |
| **gui.py**        | Pygame-based graphical interface                    |
| **main.py**       | CLI entry point and command routing                 |

### Statistics Tracking

All agents expose detailed move statistics through properties:

- `AIAgent.last_move_stats`: AI decision statistics
- `RandomAgent.last_move_stats`: Random move statistics
- `AlphaBetaSolver.last_search_stats`: Search algorithm metrics

Each game state maintains detailed historical logs for analysis and performance evaluation.
