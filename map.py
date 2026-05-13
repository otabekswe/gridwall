''' =========================================== Gridworld Map ===========================================
We have a map with walls, traps, a start, and a goal.
The agent can move up, down, left, and right. (No diagonal movement)
Agent gets: +10 for reaching goal, -10 for trap, -2 for wall bump, -1 for normal step.
The agent uses Q-learning algorithm.

S = Start
G = Goal
W = Wall
T = Trap
. = Empty
======================================================================================================= '''

GRIDMAP = [
    ["S", ".", ".", ".", "W", "G"],
    [".", "W", ".", ".", "W", "."],
    [".", "W", ".", "T", ".", "."],
    [".", ".", ".", "W", ".", "."],
    ["T", "W", ".", ".", ".", "."],
    [".", ".", ".", ".", "W", "."]
]


