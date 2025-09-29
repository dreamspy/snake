# Terminal Snake

A minimalist snake clone for the terminal using Python's `curses` module. The game features wraparound movement, a persistent score banner, and pause/resume support.

## Requirements

- Python 3.11 or later (standard library only on macOS/Linux)
- Terminal with support for ANSI escape codes and at least 80x24 recommended
- Windows users: `pip install windows-curses`

## Getting Started

```bash
python main.py
```

If your system defaults to Python 2, invoke the interpreter explicitly:

```bash
python3 main.py
```

## Controls

- Arrow keys to steer the snake
- `p` to pause or resume
- `q` to quit at any time

## Gameplay Notes

- The top row is reserved for the score display so the snake never overwrites it.
- The playfield wraps: crossing an edge moves the snake to the opposite side.
- Food is marked with `*`; eat it to grow your snake and increase the score.

Enjoy the retro vibe!
