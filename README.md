## GridWorld Q-Learning

This is a simple GridWorld environment with Q-Learning algorithm. It is a good example of how reinforcement learning works.

To run this project, you need to install the following dependencies:

```bash
python -m venv .venv
source .venv/bin/activate # source .venv/Scripts/activate for Windows
pip install -r requirements.txt
python main.py # python3 main.py
```

The agent will start exploring the grid and learning the optimal policy. The goal is to reach the goal (G) from the start (S) without hitting walls (W) or traps (T). It will start with random exploration and gradually learn the optimal policy. The learning rate is set to 0.01 and the discount factor is set to 0.9. The exploration rate is set to 1.0 and it will decay by 0.999 at each step.

If you have any questions, feel free to ask me at [ask@otabek.io](mailto:ask@otabek.io)
