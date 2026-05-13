import pygame
import config
import time

from qlearning import QLearningAgent
from renderer import Renderer

class GridWorld:
    def __init__(self, grid):
        self.grid = grid
        self.start_pos = self.find_cell("S")
        self.goal_pos = self.find_cell("G")
        self.agent_pos = self.start_pos
        self.steps = 0

    def find_cell(self, target):
        for row in range(len(self.grid)):
            for col in range(len(self.grid[row])):
                if self.grid[row][col] == target:
                    return (row, col)
        raise ValueError(f"Could not find cell {target}")

    def reset(self):
        self.agent_pos = self.start_pos
        self.steps = 0
        return self.get_state()

    def get_state(self):
        return self.agent_pos

    def is_out_of_bounds(self, row, col):
        return row < 0 or row >= config.GRID_ROWS or col < 0 or col >= config.GRID_COLS

    def step(self, action):
        self.steps += 1

        row, col = self.agent_pos
        d_row, d_col = config.ACTIONS[action]

        next_row = row + d_row
        next_col = col + d_col

        # Default values
        reward = -1
        done = False

        # Hit boundary
        if self.is_out_of_bounds(next_row, next_col):
            reward = -2
            next_row, next_col = row, col

        # Hit wall
        elif self.grid[next_row][next_col] == "W":
            reward = -2
            next_row, next_col = row, col

        else:
            self.agent_pos = (next_row, next_col)

            cell = self.grid[next_row][next_col]

            if cell == "G":
                reward = 10
                done = True

            elif cell == "T":
                reward = -10
                done = True

        # Stop episodes that go too long
        if self.steps >= config.MAX_STEPS_PER_EPISODE:
            done = True

        return self.get_state(), reward, done


def main():
    pygame.init()

    screen = pygame.display.set_mode((config.WINDOW_WIDTH, config.WINDOW_HEIGHT))
    pygame.display.set_caption("Gridworld Q-Learning")

    font = pygame.font.SysFont("Arial", 28)
    small_font = pygame.font.SysFont("Arial", 22)

    clock = pygame.time.Clock()

    grid = [
        ["S", ".", ".", ".", "W", "G"],
        [".", "W", ".", ".", "W", "."],
        [".", "W", ".", "T", ".", "."],
        [".", ".", ".", "W", ".", "."],
        ["T", "W", ".", ".", ".", "."],
        [".", ".", ".", ".", "W", "."],
    ]

    env = GridWorld(grid)
    agent = QLearningAgent()
    renderer = Renderer(screen, font, small_font)

    state = env.reset()

    running = True
    paused = False
    show_policy = True

    episode = 1
    episode_reward = 0
    successes = 0
    failures = 0

    # Step timing — decouple agent steps from render FPS
    steps_per_second = config.STEPS_PER_SECOND
    step_accumulator = 0.0
    last_time = time.time()

    # Episode pause
    episode_pause_until = 0.0

    while running:
        clock.tick(config.FPS)

        now = time.time()
        dt = now - last_time
        last_time = now

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

                elif event.key == pygame.K_SPACE:
                    paused = not paused

                elif event.key == pygame.K_p:
                    show_policy = not show_policy

                elif event.key == pygame.K_r:
                    agent = QLearningAgent()
                    state = env.reset()
                    episode = 1
                    episode_reward = 0
                    successes = 0
                    failures = 0
                    step_accumulator = 0.0
                    episode_pause_until = 0.0

                # Speed controls
                elif event.key in (pygame.K_EQUALS, pygame.K_PLUS, pygame.K_KP_PLUS):
                    steps_per_second = min(
                        config.MAX_STEPS_PER_SECOND,
                        steps_per_second + (1 if steps_per_second < 10 else 5)
                    )

                elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                    steps_per_second = max(
                        config.MIN_STEPS_PER_SECOND,
                        steps_per_second - (1 if steps_per_second <= 10 else 5)
                    )

        # ── Agent stepping ───────────────────────────────────────────
        if not paused and now >= episode_pause_until:
            step_accumulator += dt * steps_per_second

            while step_accumulator >= 1.0:
                step_accumulator -= 1.0

                action = agent.choose_action(state)
                next_state, reward, done = env.step(action)
                agent.learn(state, action, reward, next_state)

                state = next_state
                episode_reward += reward

                if done:
                    row, col = env.agent_pos
                    final_cell = env.grid[row][col]

                    if final_cell == "G":
                        successes += 1
                        renderer.trigger_flash(success=True)
                    else:
                        failures += 1
                        renderer.trigger_flash(success=False)

                    agent.decay_epsilon()

                    episode += 1
                    episode_reward = 0
                    state = env.reset()

                    # Pause briefly so user sees outcome
                    episode_pause_until = now + config.EPISODE_PAUSE_DURATION
                    step_accumulator = 0.0
                    break  # Don't process more steps during pause

        # ── Render ───────────────────────────────────────────────────
        stats = {
            "episode": episode,
            "step": env.steps,
            "episode_reward": episode_reward,
            "successes": successes,
            "failures": failures,
        }

        renderer.draw(env, agent, stats, show_policy=show_policy, speed=steps_per_second)

    pygame.quit()


if __name__ == "__main__":
    main()