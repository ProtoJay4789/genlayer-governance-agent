"""
Governance Agent Demo - Standalone simulation (no GenLayer runtime needed).

Simulates multi-source governance proposals and runs through the
5-dimension scoring engine with vote recommendations.

Run: python scripts/demo.py
"""

import sys
import os

# Mock genlayer module for standalone execution
from unittest.mock import MagicMock


class MockStorageDescriptor:
    """Descriptor that mimics GenLayer Storage class attributes."""

    def __init__(self, type_arg=None):
        self.type_arg = type_arg
        self.name = None

    def __set_name__(self, owner, name):
        self.name = name

    def _make_default(self):
        return {} if self.type_arg is dict else [] if self.type_arg is list else {}

    def __get__(self, instance, owner):
        if instance is None:
            return self
        attr_name = f'_genlayer_storage_{self.name}'
        if not hasattr(instance, attr_name):
            setattr(instance, attr_name, self._make_default())
        storage_obj = getattr(instance, attr_name)
        return MockStorageInstance(storage_obj)

    def __set__(self, instance, value):
        attr_name = f'_genlayer_storage_{self.name}'
        current = getattr(instance, attr_name, None)
        if current is value:
            return
        if current is not None and isinstance(current, dict) and isinstance(value, dict):
            current.clear()
            current.update(value)
        elif current is not None and isinstance(current, list) and isinstance(value, list):
            current.clear()
            current.extend(value)
        else:
            setattr(instance, attr_name, value)


class MockStorageInstance:
    """Transparent wrapper around dict/list for Storage mock."""

    def __init__(self, data):
        self._data = data

    def get_or_default(self, default=None):
        if self._data is None:
            return default if default is not None else {}
        return self._data

    def __setitem__(self, key, value):
        self._data[key] = value

    def __getitem__(self, key):
        return self._data[key]

    def __contains__(self, key):
        return key in self._data

    def __len__(self):
        return len(self._data)

    def __iter__(self):
        return iter(self._data)


class MockStorageFactory:
    def __init__(self, type_arg):
        self._type_arg = type_arg

    def __call__(self):
        return MockStorageDescriptor(type_arg=self._type_arg)


class MockStorage:
    def __class_getitem__(cls, type_arg):
        return MockStorageFactory(type_arg=type_arg)


mock_genlayer = MagicMock()
mock_genlayer.Storage = MockStorage
mock_genlayer.contract = lambda cls: cls
mock_genlayer.gl = MagicMock()
sys.modules['genlayer'] = mock_genlayer

# Now import from contracts
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'contracts'))
from governance_agent import GovernanceAgent, SCORING_WEIGHTS


# Simulated proposals for demo
DEMO_PROPOSALS = [
    ("prop_treasury_001", "snapshot", "Increase Treasury Allocation for Dev Grants"),
    ("prop_fee_002", "tally", "Reduce Protocol Fee from 0.3% to 0.1%"),
    ("prop_emergency_003", "snapshot", "Emergency: Patch Critical Vulnerability"),
    ("prop_collateral_004", "tally", "Add New Collateral Type: cbETH"),
    ("prop_delegate_005", "boardroom", "Delegate Voting Power to Multisig"),
    ("prop_audit_006", "snapshot", "Fund Security Audit for V3 Upgrade"),
]


def print_header(title: str) -> None:
    """Print a formatted header."""
    print("\n" + "=" * 65)
    print(f"  📋 {title}")
    print("=" * 65)


def print_result(result: dict) -> None:
    """Print analysis result with formatting."""
    rec = result["recommendation"]
    rec_emoji = {"FOR": "🟢", "ABSTAIN": "🟡", "AGAINST": "🔴"}
    total = result["total_score"]

    print(f"\n  📝 Title: {result['title']}")
    print(f"  🌐 Source: {result['source'].upper()}")
    print(f"\n  📊 Dimension Scores:")
    print(f"     Alignment:    {result['scores']['alignment']:3d}/100  (weight: {SCORING_WEIGHTS['alignment']:.0%})")
    print(f"     Participation: {result['scores']['participation']:3d}/100  (weight: {SCORING_WEIGHTS['participation']:.0%})")
    print(f"     Urgency:      {result['scores']['urgency']:3d}/100  (weight: {SCORING_WEIGHTS['urgency']:.0%})")
    print(f"     Risk:         {result['scores']['risk']:3d}/100  (weight: {SCORING_WEIGHTS['risk']:.0%})")
    print(f"     Sentiment:    {result['scores']['sentiment']:3d}/100  (weight: {SCORING_WEIGHTS['sentiment']:.0%})")
    print(f"\n  🎯 Total Score: {total}/100")
    print(f"  {rec_emoji[rec]} Recommendation: {rec}")
    print(f"  📈 Confidence: {result['confidence']}%")


def main():
    """Run the demo simulation."""
    print("\n" + "🏛️ " * 25)
    print("  GENLAYER GOVERNANCE AGENT - STANDALONE DEMO")
    print("🏛️ " * 25)
    print("\nSimulating multi-source governance proposals...")
    print("This demonstrates the 5-dimension scoring engine.\n")

    agent = GovernanceAgent()

    # Analyze each proposal
    for proposal_id, source, title in DEMO_PROPOSALS:
        print_header(title)
        result = agent.analyze_proposal(proposal_id, source)
        print_result(result)

        # Cast vote based on recommendation
        vote = agent.cast_vote(
            proposal_id,
            result["recommendation"],
            f"Score: {result['total_score']}/100"
        )
        print(f"\n  ✅ Vote cast: {vote['direction']}")

    # Summary
    print("\n" + "=" * 65)
    print("📋 SUMMARY")
    print("=" * 65)
    print(f"  Proposals analyzed: {len(DEMO_PROPOSALS)}")

    history = agent.get_history()
    for_votes = sum(1 for h in history if h["direction"] == "FOR")
    abstain_votes = sum(1 for h in history if h["direction"] == "ABSTAIN")
    against_votes = sum(1 for h in history if h["direction"] == "AGAINST")
    print(f"  FOR votes: {for_votes}  |  ABSTAIN: {abstain_votes}  |  AGAINST: {against_votes}")

    print(f"\n  Scoring Dimensions: {len(SCORING_WEIGHTS)}")
    print(f"  Weights: {', '.join(f'{k}={v:.0%}' for k, v in SCORING_WEIGHTS.items())}")
    print(f"\n  This scoring logic is wrapped in a GenLayer Intelligent Contract")
    print(f"  that monitors Snapshot, Tally, and Boardroom governance sources.\n")


if __name__ == "__main__":
    main()
