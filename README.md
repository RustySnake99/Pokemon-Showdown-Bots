# ⚡ Pokémon Showdown Bots

**A collection of Python-based Pokémon Showdown battle bots experimenting with different decision-making algorithms.**

This repository contains autonomous Pokémon battle bots built using [poke-env](https://github.com/hsahovic/poke-env). Each bot implements a different strategy for selecting moves and making battle decisions, ranging from simple power-based choices to heuristic-driven decision-making.

The goal is to explore and experiment with algorithmic approaches to Pokémon battles.

---

## 📌 Table of Contents

- [Overview](#-overview)
- [Available Bots](#-available-bots)
  - [Basic Bot](#1-basic-bot)
  - [Heuristic Bot](#2-heuristic-bot)
- [Getting Started](#-getting-started)
- [Configuration](#-configuration)
- [Running the Bots](#-running-the-bots)
- [How It Works](#-how-it-works)
- [Technologies Used](#-technologies-used)
- [Future Improvements](#-future-improvements)
- [Disclaimer](#-disclaimer)

---

## 🎮 Overview

Pokémon battles involve numerous decisions, from choosing the most effective move to determining when switching Pokémon is advantageous.

This project explores how such decisions can be automated using Python.

Currently, the repository features two approaches:

| Bot | Strategy | Decision Making |
|:---|:---|:---|
| `basic_bot.py` | Power-based | Selects the move with the highest base power |
| `heuristic_bot.py` | Heuristic-based | Evaluates move effectiveness and considers switching |

Both bots are designed to challenge other players in **Generation 9 Random Battles** on Pokémon Showdown.

## 🤖 Available Bots

### 1. Basic Bot

**File:** `basic_bot.py`

The Basic Bot implements a straightforward move-selection strategy.

It evaluates all currently available moves and selects the one with the highest base power.

**Features:**
- Prioritizes moves with higher base power.
- Automatically selects a random move when no regular moves are available.
- Challenges a specified Pokémon Showdown username.
- Uses asynchronous execution through Python's `asyncio`.

**Decision Logic:**

1. Retrieve all available moves.
2. Find the move with the highest base power.
3. Select that move.
4. If no moves are available, choose a random move.

This bot serves as a simple baseline for experimenting with more sophisticated battle strategies.

### 2. Heuristic Bot

**File:** `heuristic_bot.py`

The Heuristic Bot introduces a more advanced decision-making approach.

Instead of considering only raw move power, it assigns scores to moves using multiple battle-related factors.

**Features:**
- Evaluates moves using base power.
- Considers type effectiveness against the opponent.
- Accounts for move accuracy.
- Incorporates Same-Type Attack Bonus (STAB).
- Evaluates defensive type matchups.
- Considers switching Pokémon when the current position is unfavorable.
- Falls back to random move selection when necessary.

**Move Evaluation**

Each move receives a score based on the following factors:

| Factor | Description |
|:---|:---|
| Base Power | Higher-powered moves receive higher scores. |
| Type Effectiveness | Moves that are more effective against the opponent are preferred. |
| Accuracy | More accurate moves receive higher scores. |
| STAB | Moves matching the user's Pokémon type receive a bonus. |

The scoring formula is:

```python
score = move.base_power

score *= opponent.damage_multiplier(move)
score *= move.accuracy

if move.type in user.types:
    score *= 1.5
```

**Switching Logic**

The bot also evaluates whether switching Pokémon would provide a better defensive matchup.

A configurable `switch_threshold` determines when switching should be considered:

```python
switch_threshold = 40
```

When the best available move scores below this threshold, the bot evaluates available switches and selects a Pokémon with a more favorable defensive matchup when possible.

If switching is not advantageous, it proceeds with its best-scoring move.

---

## 🚀 Getting Started

### Prerequisites

Make sure you have the following installed:

- Python 3.9 or later
- pip (Python package manager)
- A Pokémon Showdown account

### 1. Clone the Repository

```bash
git clone https://github.com/RustySnake99/Pokemon-Showdown-Bots.git

cd Pokemon-Showdown-Bots
```

### 2. Install Dependencies

Install the required Python packages:

```bash
pip install poke-env python-dotenv
```

### 3. Configure Environment Variables

Create a `.env` file in the root directory:

```env
BOT_USERNAME=your_username
BOT_PASSWORD=your_password
```

Replace the placeholders with your Pokémon Showdown account credentials.

**Important:** Never commit your `.env` file or expose your account credentials publicly.

---

## ⚙️ Configuration

Both bots use environment variables for authentication.

| Variable | Description |
|:---|:---|
| `BOT_USERNAME` | Pokémon Showdown account username |
| `BOT_PASSWORD` | Pokémon Showdown account password |

The battle format is currently configured as:

```python
battle_format="gen9randombattle"
```

This can be modified in either bot's source code to experiment with other supported battle formats.

---

## 🧠 How It Works

The bots are implemented using the `Player` class provided by `poke-env`.

Each bot overrides the `choose_move()` method, which determines the action to take during a battle.

The general execution flow is:

```text
       Start Bot
           |
           v
  Load Environment Variables
           |
           v
  Initialize Bot & Account
           |
           v
  Enter Opponent Username
           |
           v
     Send Challenge
           |
           v
      Start Battle
           |
           v
   Evaluate Battle State
           |
           v
    Choose Best Action
           |
           v
     Execute Decision
```

The two bots differ primarily in how they evaluate available battle actions.

---

## 🛠️ Technologies Used

| Technology | Purpose |
|:---|:---|
| [Python](https://www.python.org/) | Core programming language |
| [poke-env](https://github.com/hsahovic/poke-env) | Pokémon Showdown battle interaction and simulation |
| [asyncio](https://docs.python.org/3/library/asyncio.html) | Asynchronous execution |
| [python-dotenv](https://pypi.org/project/python-dotenv/) | Environment variable management |

---

## 🔮 Future Improvements

There are plenty of opportunities to make these bots smarter!

Some potential additions include:

- [ ] Advanced damage calculation and move prediction.
- [ ] Better switching strategies.
- [ ] Status condition awareness.
- [ ] Prediction of the opponent's next move.
- [ ] Consideration of remaining Pokémon and team composition.
- [ ] Support for additional battle formats.
- [ ] Machine Learning-based decision-making.
- [ ] Reinforcement Learning for adaptive battle strategies.
- [ ] Performance comparisons between different algorithms.

---

## ⚠️ Disclaimer

This project is intended for educational purposes and experimentation with artificial intelligence, heuristic algorithms, and automated decision-making.

Pokémon and Pokémon Showdown are properties of their respective owners. This project is an independent fan-made project and is not affiliated with, endorsed by, or associated with Nintendo, Game Freak, The Pokémon Company, or Pokémon Showdown.

Please respect Pokémon Showdown's rules and terms of service when using automated bots.

---

## ⭐ Support

If you find this project interesting, consider giving the repository a **star**!

Contributions, suggestions, and ideas for new battle strategies are always welcome.

**Happy Battling!** ⚡