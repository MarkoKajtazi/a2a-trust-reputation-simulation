# Agent Trust & Reputation Simulation

Diploma thesis (Software Engineering, North Macedonia) investigating trust and reputation mechanisms for autonomous agent-to-agent (A2A) payment scenarios with no human in the loop.

**Research question:** How does an agent decide whether it is safe to execute a transaction with an unknown counterparty in autonomous A2A payment scenarios?

## Architecture

The simulation mirrors smart contract architecture without using any blockchain technology. The **Facilitator** acts as the smart contract — all state mutations (registration, escrow, settlement, reviews) go through it. No agent can directly modify shared state.

### Transaction Flow

1. Buyer discovers sellers via the Facilitator
2. Buyer locks funds in escrow through the Facilitator
3. Seller is invoked to deliver the service
4. Facilitator settles the escrow (releases funds to seller on success, refunds buyer on failure)
5. Buyer submits a review (only accepted if a matching transaction exists in the ledger)

### Smart Contract Principles

- **Staked registration**: sellers deposit a minimum stake to register; stake is forfeited on deregister
- **Escrow-based payments**: funds are locked before delivery, preventing direct loss on fraud
- **Proof-of-transaction reviews**: only buyers who completed a transaction with a seller can review them (one review per transaction)
- **Append-only ledger**: all completed transactions are recorded immutably
- **Agents interact only through the Facilitator API**: no direct state mutation

## Structure

```
simulation/
  agents/
    base.py          # AgentCard dataclass, DID generation
    buyer.py         # BuyerAgent — discovers sellers, creates escrow, invokes, reviews
    seller.py        # SellerAgent — registers with stake, responds to invocations
  facilitator.py     # Smart contract simulation: registration, escrow, settlement, reviews
  marketplace.py     # Mesa model: spawns agents, runs steps, collects metrics
run_experiment.py    # Entry point — runs the simulation
```

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python run_experiment.py
```

## Dependencies

- mesa >= 2.3
- numpy >= 1.26
- pandas >= 2.2