from lib import Application, NaiveProposer, NonDeterministicProposer, MINLPProposer, Item, OptimizationMetrics, System, BruteforceProposer

def app() -> None:
    app = Application()
    app.run()

def bruteforce_proposer() -> None:
    bruteProposer = BruteforceProposer()
    system = bruteProposer(
        Item.bronze_ingot(), 
        OptimizationMetrics(throughput=0.11))
    system.illustrate(layout="hierarchical")

def naive_proposer() -> None:
    naiveProposer = NaiveProposer()
    system = naiveProposer(
        Item.bronze_ingot(), 
        OptimizationMetrics(throughput=0.11))
    system.illustrate(layout="hierarchical")

def nd_proposer() -> None:
    nd_proposer = NonDeterministicProposer()
    system, _ = nd_proposer(
        Item.bronze_ingot(), 
        OptimizationMetrics(throughput=0.11))
    system.illustrate(layout="hierarchical")

def minlp_proposer() -> None:
    minlp_p = MINLPProposer()
    system = minlp_p(
        Item.bronze_ingot(),
        OptimizationMetrics(throughput=0.11),
    )
    system.illustrate(layout="hierarchical")


def main() -> None:
    s = System.coal_to_diamond_line()

    print(s.illustrate())
    print(s.compute_throughput())

    s.compute_utilization()