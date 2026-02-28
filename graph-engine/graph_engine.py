import requests
import networkx as nx
import matplotlib.pyplot as plt
from collections import defaultdict
from datetime import datetime, timedelta

# =====================================================
# CONFIG
# =====================================================

API_URL = "http://localhost:3000/api/transactions"
VELOCITY_THRESHOLD_MINUTES = 3
BURST_WINDOW_MINUTES = 5
BURST_THRESHOLD = 3

# =====================================================
# 1. FETCH TRANSACTIONS
# =====================================================

response = requests.get(API_URL)

if response.status_code != 200:
    print("❌ Failed to fetch transactions")
    exit()

data = response.json()
transactions = data.get("data", [])

if not transactions:
    print("⚠️ No transactions found")
    exit()

print(f"\n✅ Fetched {len(transactions)} transactions")

# Convert timestamps
for tx in transactions:
    tx["parsed_time"] = datetime.fromisoformat(
        tx["created_at"].replace("Z", "+00:00")
    )

# =====================================================
# 2. BUILD GRAPH
# =====================================================

G = nx.DiGraph()

incoming_totals = defaultdict(float)
outgoing_totals = defaultdict(float)
incoming_times = defaultdict(list)
outgoing_times = defaultdict(list)

for tx in transactions:
    sender = tx["sender"]
    receiver = tx["receiver"]
    amount = float(tx["amount"])
    time = tx["parsed_time"]

    G.add_edge(sender, receiver, weight=amount)

    outgoing_totals[sender] += amount
    incoming_totals[receiver] += amount

    outgoing_times[sender].append(time)
    incoming_times[receiver].append(time)

# =====================================================
# 3. GRAPH METRICS
# =====================================================

degree_centrality = nx.degree_centrality(G)
betweenness = nx.betweenness_centrality(G)

# =====================================================
# 4. FEATURE CALCULATION
# =====================================================

features = {}

for node in G.nodes():

    in_deg = G.in_degree(node)
    out_deg = G.out_degree(node)

    incoming = incoming_totals[node]
    outgoing = outgoing_totals[node]

    forwarding_ratio = (
        outgoing / incoming if incoming > 0 else 0
    )

    # -----------------------------
    # Velocity Detection
    # -----------------------------
    velocity_flag = 0

    for in_time in incoming_times[node]:
        for out_time in outgoing_times[node]:
            if out_time > in_time:
                diff = (out_time - in_time).total_seconds() / 60
                if diff <= VELOCITY_THRESHOLD_MINUTES:
                    velocity_flag = 1

    # -----------------------------
    # Burst Detection
    # -----------------------------
    burst_flag = 0

    all_times = sorted(incoming_times[node] + outgoing_times[node])

    for i in range(len(all_times)):
        window_start = all_times[i]
        window_end = window_start + timedelta(minutes=BURST_WINDOW_MINUTES)

        count = sum(
            1 for t in all_times if window_start <= t <= window_end
        )

        if count >= BURST_THRESHOLD:
            burst_flag = 1

    features[node] = {
        "in_degree": in_deg,
        "out_degree": out_deg,
        "degree_centrality": degree_centrality[node],
        "betweenness": betweenness[node],
        "forwarding_ratio": forwarding_ratio,
        "velocity": velocity_flag,
        "burst": burst_flag,
        "total_incoming": incoming,
        "total_outgoing": outgoing,
    }

# =====================================================
# 5. NORMALIZATION
# =====================================================

def normalize(values):
    max_val = max(values) if values else 1
    return [v / max_val if max_val != 0 else 0 for v in values]

bet_vals = normalize([features[n]["betweenness"] for n in G.nodes()])
fwd_vals = normalize([features[n]["forwarding_ratio"] for n in G.nodes()])

for idx, node in enumerate(G.nodes()):
    features[node]["betweenness_norm"] = bet_vals[idx]
    features[node]["forwarding_norm"] = fwd_vals[idx]

# =====================================================
# 6. RISK SCORE CALCULATION
# =====================================================

risk_scores = {}

for node in G.nodes():

    risk = (
        0.35 * features[node]["velocity"]
        + 0.25 * features[node]["forwarding_norm"]
        + 0.2 * features[node]["betweenness_norm"]
        + 0.2 * features[node]["burst"]
    )

    risk_scores[node] = round(risk, 3)

# =====================================================
# 7. PRINT FRAUD REPORT
# =====================================================

print("\n==============================")
print("        FRAUD REPORT")
print("==============================")

for node in G.nodes():

    print(f"\nNode: {node}")
    print(f"  Risk Score: {risk_scores[node]}")
    print(f"  Velocity Flag: {features[node]['velocity']}")
    print(f"  Forwarding Ratio: {features[node]['forwarding_ratio']:.2f}")
    print(f"  Betweenness: {features[node]['betweenness']:.3f}")
    print(f"  Burst Flag: {features[node]['burst']}")

    if risk_scores[node] >= 0.7:
        print("  🚨 STATUS: HIGH RISK")
    elif risk_scores[node] >= 0.4:
        print("  ⚠️ STATUS: MEDIUM RISK")
    else:
        print("  ✅ STATUS: LOW RISK")

# =====================================================
# 8. VISUALIZATION
# =====================================================

plt.figure(figsize=(10, 7))
plt.style.use("dark_background")

pos = nx.spring_layout(G, k=1.5, iterations=100)

node_sizes = [4000 * degree_centrality[n] + 1000 for n in G.nodes()]

node_colors = [
    "red" if risk_scores[n] >= 0.7
    else "orange" if risk_scores[n] >= 0.4
    else "skyblue"
    for n in G.nodes()
]

edge_weights = nx.get_edge_attributes(G, "weight")
edge_widths = [edge_weights[e] / 50 for e in G.edges()]

nx.draw(
    G,
    pos,
    with_labels=True,
    node_size=node_sizes,
    node_color=node_colors,
    width=edge_widths,
    arrows=True,
    arrowstyle="-|>",
    arrowsize=20
)

nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_weights)

plt.title("Fraud Detection Transaction Network")
plt.show()