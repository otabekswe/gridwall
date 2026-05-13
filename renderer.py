import pygame
import math
import config


class Renderer:
    def __init__(self, screen, font, small_font):
        self.screen = screen
        self.font = font
        self.small_font = small_font

        # Pre-render some surfaces
        self._build_cell_surfaces()

        # Animation state
        self.pulse_time = 0.0
        self.flash_alpha = 0
        self.flash_color = None

    def _build_cell_surfaces(self):
        """Pre-build cell background surfaces for performance."""
        size = config.CELL_SIZE
        self.cell_surfaces = {}

        for cell_type, color in [
            (".", config.CELL_EMPTY),
            ("W", config.WALL_COLOR),
            ("G", config.GOAL_COLOR),
            ("T", config.TRAP_COLOR),
            ("S", config.START_COLOR),
        ]:
            surf = pygame.Surface((size, size), pygame.SRCALPHA)

            # Draw rounded rectangle background
            rect = pygame.Rect(2, 2, size - 4, size - 4)
            pygame.draw.rect(surf, color, rect, border_radius=8)

            # Add a subtle top highlight for depth
            if cell_type != ".":
                highlight = pygame.Surface((size - 8, 3), pygame.SRCALPHA)
                r, g, b = color[:3]
                highlight.fill((min(r + 50, 255), min(g + 50, 255), min(b + 50, 255), 60))
                surf.blit(highlight, (4, 4))

            self.cell_surfaces[cell_type] = surf

    def trigger_flash(self, success):
        """Trigger an episode-end flash effect."""
        self.flash_alpha = 180
        self.flash_color = config.FLASH_SUCCESS if success else config.FLASH_FAILURE

    def draw(self, env, agent, stats, show_policy=True, speed=None):
        self.screen.fill(config.BG_PRIMARY)

        # Advance animation clock
        self.pulse_time += 1.0 / config.FPS

        self.draw_grid(env)

        if show_policy:
            self.draw_policy_arrows(env, agent)

        self.draw_agent(env)
        self.draw_flash_overlay()
        self.draw_side_panel(agent, stats, speed)

        pygame.display.flip()

    # ─── Grid ────────────────────────────────────────────────────────

    def draw_grid(self, env):
        for row in range(config.GRID_ROWS):
            for col in range(config.GRID_COLS):
                cell = env.grid[row][col]
                x = col * config.CELL_SIZE
                y = row * config.CELL_SIZE

                # Cell background
                surf = self.cell_surfaces.get(cell, self.cell_surfaces["."])
                self.screen.blit(surf, (x, y))

                # Glow effect for special cells
                if cell in ("G", "T", "S"):
                    self._draw_glow(x, y, cell)

                # Cell label
                if cell in ("S", "G", "T", "W"):
                    self._draw_cell_label(x, y, cell)

                # Grid line
                rect = pygame.Rect(x, y, config.CELL_SIZE, config.CELL_SIZE)
                pygame.draw.rect(self.screen, config.GRID_LINE, rect, 1)

    def _draw_glow(self, x, y, cell):
        """Draw a subtle pulsing glow behind special cells."""
        pulse = 0.5 + 0.5 * math.sin(self.pulse_time * 2.5)
        alpha = int(20 + 25 * pulse)
        size = config.CELL_SIZE

        glow_surf = pygame.Surface((size, size), pygame.SRCALPHA)

        if cell == "G":
            color = (*config.GOAL_COLOR[:3], alpha)
        elif cell == "T":
            color = (*config.TRAP_COLOR[:3], alpha)
        else:
            color = (*config.START_COLOR[:3], alpha)

        pygame.draw.rect(glow_surf, color, (0, 0, size, size), border_radius=8)
        self.screen.blit(glow_surf, (x, y))

    def _draw_cell_label(self, x, y, cell):
        """Draw the cell type label with appropriate styling."""
        labels = {"S": "START", "G": "GOAL", "T": "TRAP", "W": "▓▓"}
        text = labels.get(cell, cell)

        if cell == "W":
            color = config.WALL_HIGHLIGHT
            rendered = self.font.render(text, True, color)
        else:
            color = config.TEXT_PRIMARY
            rendered = self.small_font.render(text, True, color)

        rect = rendered.get_rect(
            center=(x + config.CELL_SIZE // 2, y + config.CELL_SIZE // 2)
        )
        self.screen.blit(rendered, rect)

    # ─── Agent ───────────────────────────────────────────────────────

    def draw_agent(self, env):
        row, col = env.agent_pos
        cx = col * config.CELL_SIZE + config.CELL_SIZE // 2
        cy = row * config.CELL_SIZE + config.CELL_SIZE // 2
        radius = config.CELL_SIZE // 3

        # Shadow
        shadow_surf = pygame.Surface((radius * 3, radius * 3), pygame.SRCALPHA)
        pygame.draw.circle(
            shadow_surf, (*config.AGENT_SHADOW, 80),
            (radius * 3 // 2, radius * 3 // 2 + 3), radius
        )
        self.screen.blit(shadow_surf, (cx - radius * 3 // 2, cy - radius * 3 // 2))

        # Main circle
        pygame.draw.circle(self.screen, config.AGENT_COLOR, (cx, cy), radius)

        # Inner highlight
        highlight_radius = radius - 4
        pygame.draw.circle(
            self.screen, config.AGENT_HIGHLIGHT,
            (cx - 3, cy - 3), highlight_radius // 2
        )

        # Outer ring
        pygame.draw.circle(
            self.screen, config.AGENT_HIGHLIGHT,
            (cx, cy), radius, 2
        )

    # ─── Policy Arrows ───────────────────────────────────────────────

    def draw_policy_arrows(self, env, agent):
        for row in range(config.GRID_ROWS):
            for col in range(config.GRID_COLS):
                cell = env.grid[row][col]
                if cell in ("W", "G", "T"):
                    continue

                state = (row, col)
                if state not in agent.q_table:
                    continue

                action = agent.best_action_for_state(state)
                q_values = agent.q_table[state]
                max_q = max(q_values)
                min_q = min(q_values)
                q_range = max_q - min_q if max_q != min_q else 1.0

                # Color intensity based on Q-value confidence
                confidence = (max_q - min_q) / max(abs(max_q), abs(min_q), 1.0)
                confidence = max(0.0, min(1.0, confidence))

                r = int(config.ARROW_COLOR[0] + (config.ARROW_HIGH_Q[0] - config.ARROW_COLOR[0]) * confidence)
                g = int(config.ARROW_COLOR[1] + (config.ARROW_HIGH_Q[1] - config.ARROW_COLOR[1]) * confidence)
                b = int(config.ARROW_COLOR[2] + (config.ARROW_HIGH_Q[2] - config.ARROW_COLOR[2]) * confidence)
                color = (r, g, b)

                cx = col * config.CELL_SIZE + config.CELL_SIZE // 2
                cy = row * config.CELL_SIZE + config.CELL_SIZE // 2

                self._draw_arrow(cx, cy, action, color)

    def _draw_arrow(self, cx, cy, action, color):
        """Draw a geometric arrow pointing in the action direction."""
        size = 12

        # Arrow direction vectors
        dirs = {0: (0, -1), 1: (0, 1), 2: (-1, 0), 3: (1, 0)}
        dx, dy = dirs[action]

        # Offset from center so it doesn't overlap the agent
        offset = 24
        ax = cx + dx * offset
        ay = cy + dy * offset

        # Triangle tip
        tip = (ax + dx * size, ay + dy * size)

        # Two base corners perpendicular to direction
        perp_x, perp_y = -dy, dx
        base1 = (ax - perp_x * (size // 2), ay - perp_y * (size // 2))
        base2 = (ax + perp_x * (size // 2), ay + perp_y * (size // 2))

        pygame.draw.polygon(self.screen, color, [tip, base1, base2])

    # ─── Flash Overlay ───────────────────────────────────────────────

    def draw_flash_overlay(self):
        """Draw a full-grid flash when an episode ends."""
        if self.flash_alpha <= 0:
            return

        grid_w = config.GRID_COLS * config.CELL_SIZE
        grid_h = config.GRID_ROWS * config.CELL_SIZE
        overlay = pygame.Surface((grid_w, grid_h), pygame.SRCALPHA)
        overlay.fill((*self.flash_color, self.flash_alpha))
        self.screen.blit(overlay, (0, 0))

        # Fade out
        self.flash_alpha = max(0, self.flash_alpha - 8)

    # ─── Side Panel ──────────────────────────────────────────────────

    def draw_side_panel(self, agent, stats, speed=None):
        panel_x = config.GRID_COLS * config.CELL_SIZE
        panel_w = config.SIDE_PANEL_WIDTH
        panel_h = config.WINDOW_HEIGHT

        # Panel background
        pygame.draw.rect(
            self.screen, config.BG_PANEL,
            pygame.Rect(panel_x, 0, panel_w, panel_h)
        )

        # Accent stripe on left edge
        pygame.draw.rect(
            self.screen, config.ACCENT,
            pygame.Rect(panel_x, 0, 3, panel_h)
        )

        y = 24

        # ── Title ────────────────────────────────────────────────────
        title = self.font.render("Gridworld RL", True, config.TEXT_PRIMARY)
        self.screen.blit(title, (panel_x + 20, y))
        y += 36

        subtitle = self.small_font.render("Q-Learning Visualizer", True, config.TEXT_MUTED)
        self.screen.blit(subtitle, (panel_x + 20, y))
        y += 40

        # ── Stats Card ──────────────────────────────────────────────
        y = self._draw_card(panel_x + 14, y, panel_w - 28, 160, [
            ("Episode", str(stats["episode"])),
            ("Step", str(stats["step"])),
            ("Reward", str(stats["episode_reward"])),
            ("Successes", str(stats["successes"])),
            ("Failures", str(stats["failures"])),
        ])
        y += 12

        # ── Win Rate ────────────────────────────────────────────────
        total = stats["successes"] + stats["failures"]
        win_rate = stats["successes"] / total if total > 0 else 0.0
        y = self._draw_progress_card(
            panel_x + 14, y, panel_w - 28,
            "Win Rate", f"{win_rate:.0%}",
            win_rate, config.SUCCESS_COLOR
        )
        y += 12

        # ── Epsilon ─────────────────────────────────────────────────
        y = self._draw_progress_card(
            panel_x + 14, y, panel_w - 28,
            "Exploration (ε)", f"{agent.epsilon:.3f}",
            agent.epsilon, config.ACCENT
        )
        y += 12

        # ── Speed ───────────────────────────────────────────────────
        if speed is not None:
            speed_label = f"{speed} steps/sec"
            speed_text = self.small_font.render(speed_label, True, config.TEXT_SECONDARY)
            self.screen.blit(speed_text, (panel_x + 20, y))
            y += 28

        # ── Controls ────────────────────────────────────────────────
        y += 4
        controls_title = self.small_font.render("Controls", True, config.TEXT_MUTED)
        self.screen.blit(controls_title, (panel_x + 20, y))
        y += 26

        controls = [
            ("SPACE", "Pause / Resume"),
            ("+  /  −", "Speed Up / Down"),
            ("P", "Toggle Arrows"),
            ("R", "Reset Learning"),
            ("ESC", "Quit"),
        ]

        for key, desc in controls:
            y = self._draw_key_hint(panel_x + 20, y, key, desc)

    def _draw_card(self, x, y, w, h, items):
        """Draw a stats card with key-value pairs."""
        card_rect = pygame.Rect(x, y, w, h)
        pygame.draw.rect(self.screen, config.BG_CARD, card_rect, border_radius=10)

        inner_y = y + 12
        for label, value in items:
            label_surf = self.small_font.render(label, True, config.TEXT_SECONDARY)
            value_surf = self.small_font.render(value, True, config.TEXT_PRIMARY)

            self.screen.blit(label_surf, (x + 14, inner_y))
            value_rect = value_surf.get_rect(right=x + w - 14, top=inner_y)
            self.screen.blit(value_surf, value_rect)

            inner_y += 26

        return y + h

    def _draw_progress_card(self, x, y, w, label, value_text, ratio, bar_color):
        """Draw a card with a label, value, and progress bar."""
        h = 62
        card_rect = pygame.Rect(x, y, w, h)
        pygame.draw.rect(self.screen, config.BG_CARD, card_rect, border_radius=10)

        # Label and value on same line
        label_surf = self.small_font.render(label, True, config.TEXT_SECONDARY)
        value_surf = self.small_font.render(value_text, True, config.TEXT_PRIMARY)
        self.screen.blit(label_surf, (x + 14, y + 10))
        value_rect = value_surf.get_rect(right=x + w - 14, top=y + 10)
        self.screen.blit(value_surf, value_rect)

        # Progress bar background
        bar_x = x + 14
        bar_y = y + 38
        bar_w = w - 28
        bar_h = 8
        pygame.draw.rect(
            self.screen, config.BG_PRIMARY,
            pygame.Rect(bar_x, bar_y, bar_w, bar_h),
            border_radius=4
        )

        # Progress bar fill
        fill_w = max(0, int(bar_w * max(0.0, min(1.0, ratio))))
        if fill_w > 0:
            pygame.draw.rect(
                self.screen, bar_color,
                pygame.Rect(bar_x, bar_y, fill_w, bar_h),
                border_radius=4
            )

        return y + h

    def _draw_key_hint(self, x, y, key, desc):
        """Draw a single control hint: [KEY]  description."""
        # Key cap background
        key_surf = self.small_font.render(key, True, config.TEXT_PRIMARY)
        key_w = key_surf.get_width() + 12
        key_h = 22

        keycap_rect = pygame.Rect(x, y, key_w, key_h)
        pygame.draw.rect(self.screen, config.BG_CARD, keycap_rect, border_radius=4)
        pygame.draw.rect(self.screen, config.GRID_LINE, keycap_rect, 1, border_radius=4)
        self.screen.blit(key_surf, (x + 6, y + 1))

        # Description
        desc_surf = self.small_font.render(desc, True, config.TEXT_MUTED)
        self.screen.blit(desc_surf, (x + key_w + 10, y + 1))

        return y + 28
