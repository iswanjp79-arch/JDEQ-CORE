import math
import random

def he_initialization(fan_in: int) -> list[float]:
    std = math.sqrt(2.0 / fan_in)
    return [random.gauss(0, std) for _ in range(fan_in)]

def xavier_initialization(fan_in: int, fan_out: int) -> list[float]:
    std = math.sqrt(2.0 / (fan_in + fan_out))
    return [random.gauss(0, std) for _ in range(fan_in * fan_out)]

def create_batches(data: list, batch_size: int) -> list[list]:
    return [data[i:i + batch_size] for i in range(0, len(data), batch_size)]
