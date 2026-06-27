from simulation.marketplace import Marketplace

m = Marketplace(n_sellers=100, n_buyers=50, seed=42)
df = m.run(steps=10)
print(df)