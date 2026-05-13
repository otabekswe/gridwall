import random
import config

from collections import defaultdict


class QLearningAgent:
    def __init__(
        self,
        learning_rate=0.15,
        discount_factor=0.95,
        epsilon=1.0,
        epsilon_decay=0.995,
        min_epsilon=0.05,
    ):
        self.q_table = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0])

        self.learning_rate = learning_rate
        self.discount_factor = discount_factor

        self.epsilon = epsilon
        self.epsilon_decay = epsilon_decay
        self.min_epsilon = min_epsilon

    def choose_action(self, state):
        # Exploration: try random action
        if random.random() < self.epsilon:
            return random.choice(list(config.ACTIONS.keys()))

        # Exploitation: choose best known action
        q_values = self.q_table[state]
        best_value = max(q_values)

        # Random tie-breaking among equally good actions
        best_actions = [
            action for action, value in enumerate(q_values)
            if value == best_value
        ]

        return random.choice(best_actions)

    def learn(self, state, action, reward, next_state):
        old_q = self.q_table[state][action]

        best_next_q = max(self.q_table[next_state])

        target = reward + self.discount_factor * best_next_q

        new_q = old_q + self.learning_rate * (target - old_q)

        self.q_table[state][action] = new_q

    def decay_epsilon(self):
        self.epsilon = max(
            self.min_epsilon,
            self.epsilon * self.epsilon_decay
        )

    def best_action_for_state(self, state):
        q_values = self.q_table[state]
        best_value = max(q_values)

        best_actions = [
            action for action, value in enumerate(q_values)
            if value == best_value
        ]

        return random.choice(best_actions)
