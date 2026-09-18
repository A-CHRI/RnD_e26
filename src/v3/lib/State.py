from enum import Enum

class State(Enum):
    IDLE = 0
    OPTIMAL = 1,
    STARVED = 2,
    CONGESTED = 3
    