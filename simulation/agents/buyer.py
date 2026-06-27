import mesa
from simulation.agents.base import generate_did


class BuyerAgent(mesa.Agent):
    def __init__(self, balance: float, model):
        super().__init__(model)
        self.did = generate_did()
        self.balance = balance

    def step(self):
        if self.balance <= 0:
            return

        candidates = self.model.facilitator.discover("service-deliver")
        if not candidates:
            return

        seller_card = candidates[0]
        seller = self.model.facilitator.get_agent(seller_card.did)
        if seller is None:
            return

        tx_id = self.model.facilitator.create_escrow(
            buyer_did=self.did,
            seller_did=seller.did,
            amount=seller.price,
        )
        if tx_id is None:
            return

        success = seller.invoke({"buyer_did": self.did, "amount": seller.price})

        self.model.facilitator.settle_escrow(tx_id, success)

        self.model.facilitator.submit_review(
            reviewer_did=self.did,
            target_did=seller.did,
            score=1.0 if success else 0.0,
        )