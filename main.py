import curses
import random
import time

# Directions: (dy, dx)
UP = (-1, 0)
DOWN = (1, 0)
LEFT = (0, -1)
RIGHT = (0, 1)
DIRECTION_MAP = {
    curses.KEY_UP: UP,
    curses.KEY_DOWN: DOWN,
    curses.KEY_LEFT: LEFT,
    curses.KEY_RIGHT: RIGHT,
}

# Reserve the top row for the score so the snake never overwrites it.
PLAYABLE_TOP = 1


class GameState:
    """Container for all dynamic game state."""

    def __init__(self, height: int, width: int) -> None:
        self.height = height
        self.width = width
        self.snake = [self._starting_position()]
        self.direction = RIGHT
        self.next_direction = RIGHT
        self.food = self._place_food()
        self.score = 0
        self.paused = False
        self.running = True

    def _starting_position(self) -> tuple[int, int]:
        playable_height = max(self.height - PLAYABLE_TOP, 1)
        start_y = PLAYABLE_TOP + playable_height // 2
        start_x = min(max(self.width // 2, 0), max(self.width - 1, 0))
        return start_y, start_x

    def _playable_cells(self) -> list[tuple[int, int]]:
        return [(y, x) for y in range(PLAYABLE_TOP, self.height) for x in range(self.width)]

    def _place_food(self) -> tuple[int, int] | None:
        available = [cell for cell in self._playable_cells() if cell not in self.snake]
        return random.choice(available) if available else None


def update(state: GameState) -> None:
    """Advance the simulation by one tick."""

    if state.paused or not state.running:
        return

    dy, dx = state.direction
    ndy, ndx = state.next_direction
    if (dy, dx) != (-ndy, -ndx):
        state.direction = state.next_direction

    head_y, head_x = state.snake[0]
    new_y = head_y + state.direction[0]
    new_x = head_x + state.direction[1]

    # Wrap around the play field while keeping the score row clear.
    if new_y < PLAYABLE_TOP:
        new_y = state.height - 1
    elif new_y >= state.height:
        new_y = PLAYABLE_TOP
    new_x %= state.width if state.width else 1

    new_head = (new_y, new_x)

    if new_head in state.snake:
        state.running = False
        return

    state.snake.insert(0, new_head)

    if state.food and new_head == state.food:
        state.score += 1
        state.food = state._place_food()
    else:
        state.snake.pop()


def render(stdscr: curses.window, state: GameState) -> None:
    """Render the current state of the game."""

    stdscr.erase()

    score_text = f"Score: {state.score}"
    if state.paused:
        score_text += " [PAUSED]"
    try:
        stdscr.addstr(0, 1, score_text[: max(state.width - 2, 0)])
    except curses.error:
        pass

    if state.food:
        try:
            stdscr.addch(state.food[0], state.food[1], "*")
        except curses.error:
            pass

    for index, (y, x) in enumerate(state.snake):
        ch = "O" if index == 0 else "o"
        try:
            stdscr.addch(y, x, ch)
        except curses.error:
            pass

    stdscr.refresh()


def handle_input(stdscr: curses.window, state: GameState) -> None:
    """Handle input for quitting, pausing, and direction changes."""

    key = stdscr.getch()
    if key == -1:
        return
    if key == ord("q"):
        state.running = False
    elif key == ord("p"):
        state.paused = not state.paused
    elif key in DIRECTION_MAP:
        new_dir = DIRECTION_MAP[key]
        dy, dx = state.direction
        ndy, ndx = new_dir
        if (dy, dx) != (-ndy, -ndx):
            state.next_direction = new_dir


def main(stdscr: curses.window) -> None:
    curses.curs_set(0)
    stdscr.nodelay(True)
    stdscr.timeout(50)
    height, width = stdscr.getmaxyx()

    if height < 3 or width < 3:
        stdscr.nodelay(False)
        stdscr.addstr(0, 0, "Window too small for snake.")
        stdscr.refresh()
        stdscr.getch()
        return

    state = GameState(height, width)

    while state.running:
        handle_input(stdscr, state)
        update(state)
        render(stdscr, state)
        time.sleep(0.05)

    stdscr.nodelay(False)
    stdscr.timeout(-1)
    message = f"Game Over! Score: {state.score}"
    message_y = min(state.height - 1, max(PLAYABLE_TOP, state.height // 2))
    message_x = max(0, (state.width - len(message)) // 2)
    try:
        stdscr.addstr(message_y, message_x, message[: state.width])
    except curses.error:
        pass
    stdscr.refresh()
    stdscr.getch()


if __name__ == "__main__":
    curses.wrapper(main)
