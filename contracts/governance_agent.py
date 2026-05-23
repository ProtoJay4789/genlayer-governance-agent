"""
Governance Agent - GenLayer Intelligent Contract
Monitors multi-source governance proposals and recommends votes using
a 5-dimension weighted scoring model.
"""

from genlayer import *
import time

# Scoring weights (total = 1.0)
SCORING_WEIGHTS = {
    "alignment": 0.30,
    "participation": 0.20,
    "urgency": 0.20,
    "risk": 0.15,
    "sentiment": 0.15,
}

# Simulated proposal database
PROPOSAL_DB = {
    "prop_treasury_001": {
        "title": "Increase Treasury Allocation for Dev Grants",
        "source": "snapshot",
        "description": "Proposal to allocate 500K from treasury to fund developer grants program",
        "alignment_score": 85,
        "participation_score": 75,
        "time_remaining_hours": 168,
        "risk_level": 0.15,
        "sentiment_score": 80,
    },
    "prop_fee_002": {
        "title": "Reduce Protocol Fee from 0.3% to 0.1%",
        "source": "tally",
        "description": "Reduce trading fees to attract more volume",
        "alignment_score": 55,
        "participation_score": 65,
        "time_remaining_hours": 336,
        "risk_level": 0.45,
        "sentiment_score": 50,
    },
    "prop_emergency_003": {
        "title": "Emergency: Patch Critical Vulnerability",
        "source": "snapshot",
        "description": "Critical security patch needed within 24 hours",
        "alignment_score": 90,
        "participation_score": 70,
        "time_remaining_hours": 18,
        "risk_level": 0.60,
        "sentiment_score": 85,
    },
    "prop_collateral_004": {
        "title": "Add New Collateral Type: cbETH",
        "source": "tally",
        "description": "Add Coinbase Wrapped Staked ETH as accepted collateral",
        "alignment_score": 70,
        "participation_score": 85,
        "time_remaining_hours": 504,
        "risk_level": 0.25,
        "sentiment_score": 75,
    },
    "prop_delegate_005": {
        "title": "Delegate Voting Power to Multisig",
        "source": "boardroom",
        "description": "Centralize voting power to a 3/5 multisig committee",
        "alignment_score": 25,
        "participation_score": 40,
        "time_remaining_hours": 720,
        "risk_level": 0.80,
        "sentiment_score": 30,
    },
    "prop_audit_006": {
        "title": "Fund Security Audit for V3 Upgrade",
        "source": "snapshot",
        "description": "Allocate 200K USDC for comprehensive V3 smart contract audit",
        "alignment_score": 90,
        "participation_score": 70,
        "time_remaining_hours": 336,
        "risk_level": 0.10,
        "sentiment_score": 90,
    },
}


@contract
class GovernanceAgent:
    # Class-level Storage descriptors — GenLayer runtime manages persistence
    proposals = Storage[dict]()
    votes = Storage[list]()
    history = Storage[list]()

    def __init__(self):
        pass

    def analyze_proposal(self, proposal_id: str, source: str) -> dict:
        """
        Analyze a governance proposal and return a recommendation.

        Args:
            proposal_id: Unique proposal identifier
            source: Data source (snapshot, tally, boardroom)

        Returns:
            dict with scores, recommendation, and confidence
        """
        # Build proposal from DB or mock
        proposal = self._build_proposal(proposal_id, source)

        # Store proposal
        self.proposals[proposal_id] = proposal

        # Run 5 scoring dimensions
        alignment = self._score_alignment(proposal)
        participation = self._score_participation(proposal)
        urgency = self._score_urgent(proposal)
        risk = self._score_risk(proposal)
        sentiment = self._score_sentiment(proposal)

        # Calculate weighted total score
        scores = {
            "alignment": alignment,
            "participation": participation,
            "urgency": urgency,
            "risk": risk,
            "sentiment": sentiment,
        }

        total_score = sum(
            scores[dim] * SCORING_WEIGHTS[dim] for dim in SCORING_WEIGHTS
        )

        # Get recommendation and confidence
        recommendation = self._recommend(total_score)
        confidence = self._calc_confidence([source])

        result = {
            "proposal_id": proposal_id,
            "title": proposal["title"],
            "source": source,
            "scores": scores,
            "total_score": round(total_score, 2),
            "recommendation": recommendation,
            "confidence": confidence,
            "timestamp": proposal.get("timestamp", 0),
        }

        return result

    def analyze_batch(self, proposals: list) -> list:
        """
        Analyze multiple proposals and return sorted by score descending.

        Args:
            proposals: List of (proposal_id, source) tuples

        Returns:
            list of analysis results sorted by total_score descending
        """
        results = []
        for proposal_id, source in proposals:
            result = self.analyze_proposal(proposal_id, source)
            results.append(result)

        # Sort by total score descending
        results.sort(key=lambda x: x["total_score"], reverse=True)
        return results

    def cast_vote(self, proposal_id: str, direction: str, reason: str) -> dict:
        """
        Record a vote for a proposal.

        Args:
            proposal_id: Proposal to vote on
            direction: "FOR", "AGAINST", or "ABSTAIN"
            reason: Explanation for the vote

        Returns:
            dict with vote confirmation
        """
        vote = {
            "proposal_id": proposal_id,
            "direction": direction,
            "reason": reason,
        }

        votes = self.votes.get_or_default([])
        votes.append(vote)
        self.votes = votes

        # Update history
        history = self.history.get_or_default([])
        history.append(vote)
        if len(history) > 50:
            history = history[-50:]
        self.history = history

        return vote

    def get_history(self) -> list:
        """Get voting history."""
        return self.history.get_or_default([])

    def get_proposal(self, proposal_id: str) -> dict:
        """Get stored proposal data."""
        return self.proposals.get_or_default({}).get(proposal_id, {})

    # --- Internal scoring methods ---

    def _build_proposal(self, proposal_id: str, source: str) -> dict:
        """Build proposal dict from DB or generate mock."""
        if proposal_id in PROPOSAL_DB:
            data = PROPOSAL_DB[proposal_id].copy()
        else:
            data = {
                "title": f"Proposal {proposal_id}",
                "source": source,
                "description": f"Governance proposal from {source}",
                "alignment_score": 50,
                "participation_score": 50,
                "time_remaining_hours": 168,
                "risk_level": 0.30,
                "sentiment_score": 50,
            }
        data["timestamp"] = time.time()
        return data

    def _score_alignment(self, proposal: dict) -> int:
        """Score alignment with protocol benefits (0-100)."""
        return max(0, min(100, proposal.get("alignment_score", 50)))

    def _score_participation(self, proposal: dict) -> int:
        """Score voter participation and engagement (0-100)."""
        return max(0, min(100, proposal.get("participation_score", 50)))

    def _score_urgent(self, proposal: dict) -> int:
        """Score urgency based on time remaining (0-100)."""
        hours = proposal.get("time_remaining_hours", 168)
        if hours <= 0:
            return 100  # Expired = max urgency
        elif hours < 24:
            return 90
        elif hours < 168:  # 7 days
            return 70
        elif hours < 720:  # 30 days
            return 50
        else:
            return 30

    def _score_risk(self, proposal: dict) -> int:
        """Score risk inversely — low risk = high score (0-100)."""
        risk_level = proposal.get("risk_level", 0.50)
        # Inverse: low risk → high score
        score = int(round((1.0 - max(0, min(1, risk_level))) * 100))
        return max(0, min(100, score))

    def _score_sentiment(self, proposal: dict) -> int:
        """Score community sentiment (0-100)."""
        return max(0, min(100, proposal.get("sentiment_score", 50)))

    def _recommend(self, score: float) -> str:
        """Generate vote recommendation based on total score."""
        if score > 70:
            return "FOR"
        elif score >= 40:
            return "ABSTAIN"
        else:
            return "AGAINST"

    def _calc_confidence(self, data_sources: list) -> int:
        """
        Calculate confidence based on data completeness.
        All 3 sources checked = 100%, fewer = proportional.
        """
        all_sources = {"snapshot", "tally", "boardroom"}
        checked = set(data_sources) & all_sources
        if len(all_sources) == 0:
            return 0
        return int(len(checked) / len(all_sources) * 100)
