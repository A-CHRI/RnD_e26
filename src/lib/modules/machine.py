from functools import lru_cache
import numpy as np

class Machine:
    def __init__(self, id: str, cost: float, processing_time_mean: float, processing_time_variance: float):
        self.id: str = id
        self.cost: float = cost
        self.processing_time_mean: float = processing_time_mean
        self.processing_time_variance: float = processing_time_variance

        # Gamma distribution parameters
        # Derived from formulas on https://en.wikipedia.org/wiki/Gamma_distribution
        self.alpha: float = processing_time_mean**2 / processing_time_variance if processing_time_variance != 0 else processing_time_mean**2
        self.beta: float = processing_time_mean / processing_time_variance if processing_time_variance != 0 else processing_time_mean

    def __eq__(self, other):
        return self.id == other.id

    def __hash__(self):
        return hash(self.id)

    @lru_cache()
    def expected_processing_time(self, monte_carlo_sampling: bool = False, num_samples: int = 1000) -> float:
        if monte_carlo_sampling:
            return self.get_processing_time_instances(num_samples).mean().item()
        # Theoretical E[t] of gamma distribution
        return self.alpha / self.beta

    def get_processing_time_instances(self, n: int = 1):
        if self.processing_time_variance == 0:
            return np.full(n, self.processing_time_mean)
        samples = np.random.gamma(self.alpha, 1 / self.beta, n) # expects theta, not beta
        return samples
