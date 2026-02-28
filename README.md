# GraphGuard: Cross-Channel Mule Detection Engine

GraphGuard is a real-time, graph-based fraud detection system designed to identify high-velocity money mule networks operating across multiple transaction channels (UPI, App, Wallet, ATM).

Instead of analyzing transactions in isolation, GraphGuard models financial activity as a directed, weighted network and applies behavioral + structural analysis to detect coordinated fraud patterns.

---

## Problem

Money mule accounts rapidly receive and forward funds across different channels within minutes to avoid detection. Traditional rule-based systems analyze transactions independently and often fail to detect:

- Cross-channel movement
- High-velocity forwarding
- Coordinated fraud rings
- Bridge accounts in mule chains

Fraud is not a single-transaction problem — it is a network and velocity problem.

---

## Solution Overview

GraphGuard builds a unified entity graph:

- Accounts → Nodes
- Transactions → Directed weighted edges

The system extracts behavioral and network-based features and computes a hybrid risk score (0–1) for each account.

High-risk accounts and suspicious clusters are flagged in near real-time.

---

## Architecture

Transaction → Node.js API → PostgreSQL  
 ↓  
 Graph Engine (Python)  
 ↓  
 Feature Extraction + Risk Scoring  
 ↓  
 Fraud Ring Detection + Visualization

---

## Tech Stack

- Node.js (Express) — Transaction ingestion API
- PostgreSQL — Structured transaction storage
- Python — Graph intelligence engine
- NetworkX — Directed graph modeling
- Matplotlib — Network visualization

The architecture is modular and easily extensible to ML models (e.g., XGBoost or GNN).

---

## Fraud Detection Logic

For each account, the system computes:

### Behavioral Features

- Velocity detection (rapid fund forwarding within minutes)
- Forwarding ratio (outgoing / incoming)
- Burst detection (multiple transactions in short window)

### Network Features

- In-degree / Out-degree
- Degree centrality
- Betweenness centrality (bridge detection)
- Connected component analysis (fraud ring detection)

---

## Risk Scoring Model

Risk score is computed using a weighted hybrid model:

Risk =
0.35 × Velocity

- 0.25 × Forwarding Ratio
- 0.20 × Betweenness
- 0.20 × Burst Activity

Outputs:

- Low Risk
- Medium Risk
- High Risk (Flagged)

---

## Key Capabilities

- Cross-channel integration
- Network-aware anomaly detection
- Fraud ring detection
- Explainable risk scoring
- Real-time scoring prototype

---

## Project Structure

/project-root  
│  
├── transaction-api/ → Node.js REST API  
├── graph-engine/ → Python fraud engine  
├── README.md  
└── .gitignore

---

## Future Enhancements

- Machine Learning integration (XGBoost)
- Graph Neural Networks (GNN)
- Real-time streaming ingestion
- Risk propagation across neighbors
- Precision/Recall evaluation metrics

---

## Why This Matters

Fraud detection systems must evolve from static transaction rules to network-level intelligence.

GraphGuard shifts detection from isolated transaction analysis to graph-aware fraud intelligence, enabling early detection of coordinated mule networks.

---

## Author

Arjun Agnihotri  
Hackathon Submission — Cross-Channel Mule Account Detection
