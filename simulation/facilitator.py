from dataclasses import dataclass
from simulation.agents.base import AgentCard
from enum import Enum

class EscrowStatus(Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    REFUNDED = "refunded"
    DISPUTED = "disputed"

@dataclass
class Escrow:
    tx_id: str
    buyer_did: str
    seller_did: str
    amount: float
    status: EscrowStatus

@dataclass
class Transaction:
    tx_id: str
    buyer_did: str
    seller_did: str
    amount: float
    success: bool
    step: int

@dataclass
class Review:
    reviewer_did: str
    target_did: str
    score: float
    step: int = 0

class Facilitator:
    MIN_STAKE = 50.0

    def __init__(self):
        self.registry: dict[str, AgentCard] = {}
        self.escrows: dict[str, Escrow] = {}
        self.ledger: list[Transaction] = []
        self.reviews: list[Review] = []
        self._did_to_agent: dict[str, object] = {}
        self._tx_counter: int = 0

    def register(self, agent, deposit: float, current_step: int) -> bool:
        if agent.did in self.registry:
            return False
        if deposit < self.MIN_STAKE:
            return False
        if agent.balance < deposit:
            return False

        agent.balance -= deposit
        agent.card.stake = deposit
        agent.card.registered_at = current_step

        self.registry[agent.did] = agent.card
        self._did_to_agent[agent.did] = agent
        return True

    def deregister(self, did: str) -> bool:
        if did not in self.registry:
            return False

        self.registry.pop(did)
        self._did_to_agent.pop(did, None)
        return True

    def link_agent(self, did: str, agent):
        self._did_to_agent[did] = agent

    def get_agent(self, did: str):
        return self._did_to_agent.get(did)

    def discover(self,  capability: str) -> list[AgentCard]:
        return [
            card for card in self.registry.values()
            if capability in card.capabilities
        ]

    def resolve(self, did: str) -> AgentCard | None:
        return self.registry.get(did)

    def create_escrow(self, buyer_did, seller_did, amount):
        buyer = self._did_to_agent.get(buyer_did)

        if buyer is None or self.registry.get(seller_did) is None:
            return None

        if amount <= 0:
            return None

        if buyer.balance < amount:
            return None

        buyer.balance -= amount
        self._tx_counter += 1
        tx_id = f"tx_{self._tx_counter}"
        self.escrows[tx_id] = Escrow(tx_id, buyer_did, seller_did, amount, EscrowStatus.PENDING)
        return tx_id

    def settle_escrow(self, tx_id: str, success: bool, current_step: int = 0) -> bool:
        escrow = self.escrows.get(tx_id)
        if escrow is None:
            return False
        if escrow.status != EscrowStatus.PENDING:
            return False

        buyer = self._did_to_agent.get(escrow.buyer_did)
        seller = self._did_to_agent.get(escrow.seller_did)

        if success:
            escrow.status = EscrowStatus.COMPLETED
            if seller:
                seller.balance += escrow.amount
        else:
            escrow.status = EscrowStatus.REFUNDED
            if buyer:
                buyer.balance += escrow.amount

        self.ledger.append(Transaction(
            tx_id=escrow.tx_id,
            buyer_did=escrow.buyer_did,
            seller_did=escrow.seller_did,
            amount=escrow.amount,
            success=success,
            step=current_step,
        ))
        return True

    def submit_review(self, reviewer_did: str, target_did: str, score: float, step: int = 0) -> bool:
        tx_count = sum(
            1 for tx in self.ledger
            if tx.buyer_did == reviewer_did and tx.seller_did == target_did
        )
        review_count = sum(
            1 for r in self.reviews
            if r.reviewer_did == reviewer_did and r.target_did == target_did
        )
        if review_count >= tx_count:
            return False

        self.reviews.append(Review(
            reviewer_did=reviewer_did,
            target_did=target_did,
            score=score,
            step=step,
        ))
        return True

    def reviews_for(self, did: str) -> list[Review]:
        return [r for r in self.reviews if r.target_did == did]
