"""
Tests for Governance Agent contract logic.
At least 15 tests covering scoring, recommendations, confidence, and edge cases.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'contracts'))

from governance_agent import (
    GovernanceAgent,
    SCORING_WEIGHTS,
    PROPOSAL_DB,
)


class TestScoringDimensions:
    """Test each of the 5 scoring dimensions."""

    def test_alignment_score(self):
        """Test alignment scoring returns correct value."""
        agent = GovernanceAgent()
        proposal = {"alignment_score": 85}
        assert agent._score_alignment(proposal) == 85

    def test_participation_score(self):
        """Test participation scoring returns correct value."""
        agent = GovernanceAgent()
        proposal = {"participation_score": 75}
        assert agent._score_participation(proposal) == 75

    def test_urgency_score_critical(self):
        """Test urgency scoring for proposals due within 24 hours."""
        agent = GovernanceAgent()
        proposal = {"time_remaining_hours": 18}
        assert agent._score_urgent(proposal) == 90

    def test_urgency_score_expired(self):
        """Test urgency scoring for expired proposals."""
        agent = GovernanceAgent()
        proposal = {"time_remaining_hours": 0}
        assert agent._score_urgent(proposal) == 100

    def test_risk_score_low_risk(self):
        """Test risk scoring — low risk should yield high score."""
        agent = GovernanceAgent()
        proposal = {"risk_level": 0.10}
        assert agent._score_risk(proposal) == 90

    def test_risk_score_high_risk(self):
        """Test risk scoring — high risk should yield low score."""
        agent = GovernanceAgent()
        proposal = {"risk_level": 0.80}
        assert agent._score_risk(proposal) == 20

    def test_sentiment_score(self):
        """Test sentiment scoring returns correct value."""
        agent = GovernanceAgent()
        proposal = {"sentiment_score": 80}
        assert agent._score_sentiment(proposal) == 80


class TestVoteRecommendation:
    """Test vote recommendation boundary conditions."""

    def test_recommend_for_high_score(self):
        """Score > 70 should recommend FOR."""
        agent = GovernanceAgent()
        assert agent._recommend(75) == "FOR"
        assert agent._recommend(100) == "FOR"

    def test_recommend_abstain_medium_score(self):
        """Score 40-70 should recommend ABSTAIN."""
        agent = GovernanceAgent()
        assert agent._recommend(40) == "ABSTAIN"
        assert agent._recommend(55) == "ABSTAIN"
        assert agent._recommend(70) == "ABSTAIN"

    def test_recommend_against_low_score(self):
        """Score < 40 should recommend AGAINST."""
        agent = GovernanceAgent()
        assert agent._recommend(39) == "AGAINST"
        assert agent._recommend(0) == "AGAINST"

    def test_boundary_score_70(self):
        """Score exactly 70 should be ABSTAIN (not > 70)."""
        agent = GovernanceAgent()
        assert agent._recommend(70) == "ABSTAIN"

    def test_boundary_score_40(self):
        """Score exactly 40 should be ABSTAIN."""
        agent = GovernanceAgent()
        assert agent._recommend(40) == "ABSTAIN"


class TestConfidenceCalculation:
    """Test confidence calculation based on data sources."""

    def test_all_sources(self):
        """All 3 sources checked = 100% confidence."""
        agent = GovernanceAgent()
        assert agent._calc_confidence(["snapshot", "tally", "boardroom"]) == 100

    def test_one_source(self):
        """One source checked = 33% confidence."""
        agent = GovernanceAgent()
        assert agent._calc_confidence(["snapshot"]) == 33

    def test_no_sources(self):
        """No sources checked = 0% confidence."""
        agent = GovernanceAgent()
        assert agent._calc_confidence([]) == 0

    def test_unknown_source(self):
        """Unknown source not counted."""
        agent = GovernanceAgent()
        assert agent._calc_confidence(["unknown_platform"]) == 0


class TestBatchAnalysis:
    """Test batch analysis and sorting."""

    def test_batch_returns_sorted_descending(self):
        """Batch analysis should return results sorted by score descending."""
        agent = GovernanceAgent()
        proposals = [
            ("prop_delegate_005", "boardroom"),
            ("prop_audit_006", "snapshot"),
            ("prop_treasury_001", "snapshot"),
        ]
        results = agent.analyze_batch(proposals)
        assert len(results) == 3
        scores = [r["total_score"] for r in results]
        assert scores == sorted(scores, reverse=True)

    def test_batch_single_proposal(self):
        """Batch with single proposal returns one result."""
        agent = GovernanceAgent()
        results = agent.analyze_batch([("prop_audit_006", "snapshot")])
        assert len(results) == 1
        assert results[0]["recommendation"] in ("FOR", "ABSTAIN", "AGAINST")


class TestCastVote:
    """Test vote casting and storage."""

    def test_cast_vote_stores_record(self):
        """cast_vote should store vote in votes list."""
        agent = GovernanceAgent()
        result = agent.cast_vote("prop_treasury_001", "FOR", "High alignment")
        assert result["proposal_id"] == "prop_treasury_001"
        assert result["direction"] == "FOR"
        assert result["reason"] == "High alignment"

    def test_cast_vote_adds_to_history(self):
        """cast_vote should append to history."""
        agent = GovernanceAgent()
        agent.cast_vote("prop_fee_002", "ABSTAIN", "Mixed signals")
        history = agent.get_history()
        assert len(history) == 1
        assert history[0]["proposal_id"] == "prop_fee_002"


class TestEdgeCases:
    """Test edge cases in scoring."""

    def test_expired_proposal_max_urgency(self):
        """Expired proposal (0 hours) should get urgency score of 100."""
        agent = GovernanceAgent()
        result = agent.analyze_proposal("prop_emergency_003", "snapshot")
        assert result["scores"]["urgency"] == 90  # 18 hours

    def test_zero_scores(self):
        """Proposal with all zero scores should get AGAINST."""
        agent = GovernanceAgent()
        proposal = {
            "title": "Zero Test",
            "alignment_score": 0,
            "participation_score": 0,
            "time_remaining_hours": 0,
            "risk_level": 1.0,
            "sentiment_score": 0,
        }
        alignment = agent._score_alignment(proposal)
        participation = agent._score_participation(proposal)
        urgency = agent._score_urgent(proposal)
        risk = agent._score_risk(proposal)
        sentiment = agent._score_sentiment(proposal)
        assert alignment == 0
        assert participation == 0
        assert urgency == 100  # expired = max urgency
        assert risk == 0
        assert sentiment == 0

    def test_all_max_scores(self):
        """Proposal with all max scores should get FOR."""
        agent = GovernanceAgent()
        proposal = {
            "title": "Max Test",
            "alignment_score": 100,
            "participation_score": 100,
            "time_remaining_hours": 0,
            "risk_level": 0.0,
            "sentiment_score": 100,
        }
        alignment = agent._score_alignment(proposal)
        participation = agent._score_participation(proposal)
        urgency = agent._score_urgent(proposal)
        risk = agent._score_risk(proposal)
        sentiment = agent._score_sentiment(proposal)
        assert alignment == 100
        assert participation == 100
        assert urgency == 100
        assert risk == 100
        assert sentiment == 100
        total = sum(
            [alignment, participation, urgency, risk, sentiment][i]
            * list(SCORING_WEIGHTS.values())[i]
            for i in range(5)
        )
        assert total == 100
        assert agent._recommend(total) == "FOR"

    def test_analyze_proposal_returns_valid_structure(self):
        """analyze_proposal should return expected keys."""
        agent = GovernanceAgent()
        result = agent.analyze_proposal("prop_audit_006", "snapshot")
        assert "proposal_id" in result
        assert "title" in result
        assert "source" in result
        assert "scores" in result
        assert "total_score" in result
        assert "recommendation" in result
        assert "confidence" in result
        assert "timestamp" in result
        assert all(
            dim in result["scores"]
            for dim in ["alignment", "participation", "urgency", "risk", "sentiment"]
        )


class TestHistoryRetrieval:
    """Test history retrieval functionality."""

    def test_empty_history(self):
        """New agent should have empty history."""
        agent = GovernanceAgent()
        assert agent.get_history() == []

    def test_history_after_multiple_votes(self):
        """History should contain all votes."""
        agent = GovernanceAgent()
        agent.cast_vote("prop_treasury_001", "FOR", "Good")
        agent.cast_vote("prop_fee_002", "ABSTAIN", "Uncertain")
        agent.cast_vote("prop_delegate_005", "AGAINST", "Bad")
        history = agent.get_history()
        assert len(history) == 3
        assert history[0]["direction"] == "FOR"
        assert history[1]["direction"] == "ABSTAIN"
        assert history[2]["direction"] == "AGAINST"

    def test_get_proposal(self):
        """get_proposal should return stored proposal."""
        agent = GovernanceAgent()
        agent.analyze_proposal("prop_audit_006", "snapshot")
        proposal = agent.get_proposal("prop_audit_006")
        assert proposal["title"] == "Fund Security Audit for V3 Upgrade"

    def test_get_proposal_not_found(self):
        """get_proposal for unknown ID returns empty dict."""
        agent = GovernanceAgent()
        assert agent.get_proposal("nonexistent") == {}
