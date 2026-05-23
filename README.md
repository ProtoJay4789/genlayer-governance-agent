# Governance Agent — GenLayer Intelligent Contract

A **multi-source governance intelligence** system built on GenLayer. It monitors governance proposals from Snapshot, Tally, and Boardroom, then recommends votes using a weighted 5-dimension scoring model.

## What It Does

The Governance Agent:
- Aggregates proposals from multiple governance platforms (Snapshot, Tally, Boardroom)
- Scores each proposal across 5 dimensions with configurable weights
- Generates vote recommendations: **FOR**, **ABSTAIN**, or **AGAINST**
- Tracks voting history and proposal analysis on-chain via GenLayer Storage

## 5-Dimension Scoring Model

Each proposal is scored 0–100 on five dimensions, then combined via weighted average:

| Dimension | Weight | Description |
|---|---|---|
| **Alignment** | 30% | How well the proposal benefits the protocol (LLM-assessed) |
| **Participation** | 20% | Quorum status, voter activity, engagement level |
| **Urgency** | 20% | Time remaining — <24hrs=90, <7d=70, <30d=50, >30d=30 |
| **Risk** | 15% | Inverse of technical/financial risk (low risk → high score) |
| **Sentiment** | 15% | Community sentiment from comments and forums |

**Vote Recommendation Thresholds:**
- Score > 70 → **FOR** 🟢
- Score 40–70 → **ABSTAIN** 🟡
- Score < 40 → **AGAINST** 🔴

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the demo (6 simulated proposals)
python scripts/demo.py

# Run tests
python -m pytest tests/ -v
```

## GenLayer Deployment

```bash
# Lint the contract
genvm-linter contracts/governance_agent.py

# Deploy via GenLayer studio
genlayer deploy contracts/governance_agent.py
```

## Project Structure

```
genlayer-governance-agent/
├── contracts/
│   └── governance_agent.py   # Main GenLayer contract
├── tests/
│   ├── conftest.py           # Mock genlayer for testing
│   └── test_agent.py         # 25+ pytest tests
├── scripts/
│   └── demo.py               # Standalone demo (6 proposals)
├── requirements.txt
└── README.md
```
