# AGENTS.md

## Project Overview

This is a Python Tkinter Snake game project. The main entry point is `snake_game_pro.py` which contains a `SnakeGamePro` class implementing the complete snake game with themes, difficulty levels, and high score tracking.

## Build and Run Commands

```bash
# Run the game
python snake_game_pro.py

# Run with Python 3 explicitly
python3 snake_game_pro.py

# Verify Python syntax
python -m py_compile snake_game_pro.py
```

## Code Style Guidelines

### Python Version and Dependencies
- Uses Python 3 standard library only (no external dependencies)
- Uses `tkinter` for GUI (built into Python)
- No type hints currently used, but they are recommended for new code

### Formatting
- 4-space indentation (standard Python)
- Maximum line length: 120 characters
- Use blank lines to separate logical sections within functions
- Two blank lines between top-level definitions (classes, functions)

### Imports
- Standard library imports first, then third-party
- Group imports from same module on single line
- Example:
  ```python
  import tkinter as tk
  import random
  import json
  import os
  from tkinter import messagebox, ttk
  ```

### Naming Conventions
- Classes: PascalCase (e.g., `SnakeGamePro`)
- Functions and variables: snake_case (e.g., `generate_food`, `game_running`)
- Constants: UPPER_SNAKE_CASE (e.g., `WIDTH`, `CELL_SIZE`, `RECORDS_FILE`)
- Private methods/attributes: prefix with underscore (e.g., `_internal_state`)
- Use descriptive names - avoid single letters except in short loops

### Classes
- One class per file (or group related small classes)
- Put class at top of file after imports and module constants
- Use `__init__` for initialization, not `__new__`
- Document classes with docstrings

### Functions
- Keep functions focused - each function should do one thing
- Maximum function length: ~50 lines (refactor larger functions)
- Use early returns for error conditions
- Document public functions with docstrings describing parameters and return values

### Error Handling
- Use specific exception types when possible
- Bare `except:` clauses are discouraged - catch specific exceptions
- Include context in error messages
- Example:
  ```python
  try:
      with open(RECORDS_FILE, 'r', encoding='utf-8') as f:
          return json.load(f)
  except (json.JSONDecodeError, IOError):
      pass  # Return default on error
  ```

### Docstrings
- Use triple-quoted strings (""")
- Russian comments are acceptable for Russian-speaking developers
- Include parameter descriptions for complex functions
- Keep docstrings in sync with code

### UI/Tkinter Specific
- Use `ttk` widgets when available for better native look
- Keep UI setup separate from game logic when possible
- Use `self.root.after()` for game loop timing
- Handle window close events gracefully

### Constants
- Define at module level (top of file)
- Group related constants together
- Use comments to explain non-obvious values
- Example:
  ```python
  WIDTH = 600
  HEIGHT = 500
  CELL_SIZE = 20
  GRID_WIDTH = WIDTH // CELL_SIZE  # 30
  ```

### Testing
- No formal test framework currently in use
- For manual testing, run the game and verify:
  - Game starts correctly
  - Snake moves with arrow keys
  - Food is consumed and score updates
  - Collision detection works
  - Theme switching works
  - High scores persist to JSON file

## File Structure

```
/
├── snake_game.py          # Main game file
├── snake_game_pro.py      # Main game file (copy)
├── snake_records.json     # High scores data file
└── snake_game_pro/        # Subdirectory with another copy
    ├── snake_game_pro.py
    └── snake_records.json
```

## Common Tasks

### Adding a new difficulty level
1. Add speed entry to `difficulty_settings` dict in `__init__`
2. Add record key to `load_records()` default return dict
3. Add radio button option in `setup_ui()`

### Adding new game feature
1. Add instance variable in `__init__`
2. Add UI element in `setup_ui()`
3. Add game logic method
4. Call logic in `game_loop()` or `move_snake()`

### Pause feature (Space key)
- State: `self.paused` boolean
- Input: handled in `on_key_press()` with `key == "space"`
- Game loop: check `if self.paused` and continue with reduced delay
- Visual: `draw_pause_overlay()` shows darkened field + "ПАУЗА" text

### Modifying themes
1. Edit colors in `apply_theme()` method
2. Update both dark and light theme sections
3. Ensure contrast ratios are accessible

### Customizing snake color and background
1. Snake colors: stored in `self.snake_colors` dict (body/head)
2. Background themes: stored in `self.bg_themes` dict (bg/grid/text)
3. Use comboboxes in `setup_ui()` for selection
4. Update `change_snake_color()` and `change_bg_theme()` methods

## Git Workflow

- No git repository initialized
- If initialized later, use conventional commits:
  - `feat:`, `fix:`, `docs:`, `refactor:`, `test:`
