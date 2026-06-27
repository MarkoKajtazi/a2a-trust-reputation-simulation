import mesa
from simulation.agents.base import AgentCard, generate_did


class SellerAgent(mesa.Agent):
    def __init__(self, price: float, balance: float, current_step: int, model):
        super().__init__(model)
        self.did = generate_did()
        self.balance = balance
        self.price = price
        self.card = AgentCard(
            did=self.did,
            capabilities=["payment-receive", "service-deliver"],
        )

        self.model.facilitator.register(self, deposit=self.model.facilitator.MIN_STAKE, current_step=current_step)

    def invoke(self, task: dict) -> bool:
        return True