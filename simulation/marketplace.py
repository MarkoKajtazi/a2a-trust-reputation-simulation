import random
import mesa
from mesa.datacollection import DataCollector

from simulation.facilitator import Facilitator
from simulation.agents.seller import SellerAgent
from simulation.agents.buyer import BuyerAgent


class Marketplace(mesa.Model):
    def __init__(
        self,
        n_sellers: int = 100,
        n_buyers: int = 50,
        seller_balance: float = 200.0,
        buyer_balance: float = 200.0,
        seed: int = None,
    ):
        super().__init__(seed=seed)
        if seed is not None:
            random.seed(seed)

        self.facilitator = Facilitator()
        self.current_step = 0

        self.sellers = [
            SellerAgent(
                price=round(random.uniform(1.0, 10.0), 2),
                balance=seller_balance,
                current_step=0,
                model=self,
            )
            for _ in range(n_sellers)
        ]

        self.buyers = []
        for _ in range(n_buyers):
            buyer = BuyerAgent(balance=buyer_balance, model=self)
            self.facilitator.link_agent(buyer.did, buyer)
            self.buyers.append(buyer)

        self.datacollector = DataCollector(
            model_reporters={
                "TotalTransactions": lambda m: len(m.facilitator.ledger),
                "SuccessfulTransactions": lambda m: sum(
                    1 for tx in m.facilitator.ledger if tx.success
                ),
                "FraudCount": lambda m: sum(
                    1 for tx in m.facilitator.ledger if not tx.success
                ),
                "FraudRate": lambda m: (
                    sum(1 for tx in m.facilitator.ledger if not tx.success)
                    / len(m.facilitator.ledger)
                    if m.facilitator.ledger else 0.0
                ),
                "ActiveSellers": lambda m: len(m.facilitator.registry),
            }
        )

    def step(self):
        random.shuffle(self.buyers)
        for buyer in self.buyers:
            buyer.step()

        self.current_step += 1
        self.datacollector.collect(self)

    def run(self, steps: int = 500):
        for _ in range(steps):
            self.step()
        return self.datacollector.get_model_vars_dataframe()