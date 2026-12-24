"""Tests for ExplainerAgent rule-based explanations."""

from datetime import date, timedelta

import pandas as pd
import pytest

from src.agents.explainer_agent import ExplainerAgent
from src.utils.therapeutic_areas import classify_therapeutic_area


class TestExplainerAgent:
    """Test ExplainerAgent class."""

    @pytest.fixture
    def agent(self):
        """Create an ExplainerAgent instance."""
        return ExplainerAgent()

    @pytest.fixture
    def sample_catalyst(self):
        """Create sample catalyst data for testing."""
        return {
            "ticker": "TEST",
            "sponsor": "Test Pharma Inc",
            "phase": "Phase 3",
            "condition": "Advanced Non-Small Cell Lung Cancer",
            "completion_date": date.today() + timedelta(days=60),
            "market_cap": 1_500_000_000,  # $1.5B
            "enrollment": 450,
            "nct_id": "NCT12345678",
            "status": "RECRUITING",
            "sponsor_class": "INDUSTRY",
            "title": "A Phase 3 Study of Drug X in Advanced NSCLC",
            "current_price": 12.50,
        }

    def test_explain_trial_what_does_trial_test(self, agent, sample_catalyst):
        """Test explanation for 'what does trial test' question."""
        explanation = agent.explain_trial(sample_catalyst, "what_does_trial_test")

        assert isinstance(explanation, str)
        assert len(explanation) > 50
        assert "Phase 3" in explanation
        assert "cancer" in explanation.lower()
        assert "Disclaimer" in explanation

    def test_explain_trial_why_completion_important(self, agent, sample_catalyst):
        """Test explanation for 'why completion important' question."""
        explanation = agent.explain_trial(sample_catalyst, "why_completion_important")

        assert isinstance(explanation, str)
        assert len(explanation) > 50
        assert "60 days" in explanation
        assert "not the date results are announced" in explanation
        assert "Disclaimer" in explanation

    def test_explain_trial_market_cap_impact(self, agent, sample_catalyst):
        """Test explanation for 'market cap impact' question."""
        explanation = agent.explain_trial(sample_catalyst, "market_cap_impact")

        assert isinstance(explanation, str)
        assert len(explanation) > 50
        assert "$1.5" in explanation or "$1.50" in explanation  # Market cap
        assert "small-cap" in explanation.lower()
        assert "volatility" in explanation.lower()

    def test_explain_trial_enrollment_significance(self, agent, sample_catalyst):
        """Test explanation for 'enrollment significance' question."""
        explanation = agent.explain_trial(sample_catalyst, "enrollment_significance")

        assert isinstance(explanation, str)
        assert len(explanation) > 50
        assert "450" in explanation  # Enrollment number
        assert "patient" in explanation.lower()

    def test_explain_trial_unknown_question_type(self, agent, sample_catalyst):
        """Test handling of unknown question type."""
        explanation = agent.explain_trial(sample_catalyst, "invalid_question")

        assert "Unknown question type" in explanation
        assert "Disclaimer" in explanation

    def test_explain_trial_missing_data(self, agent):
        """Test explanation generation with missing catalyst data."""
        minimal_catalyst = {
            "ticker": "TEST",
            "phase": "Phase 2",
            "condition": "Unknown",
        }

        explanation = agent.explain_trial(minimal_catalyst, "what_does_trial_test")

        # Should still generate explanation without crashing
        assert isinstance(explanation, str)
        assert len(explanation) > 0

    def test_explain_trial_phase_2(self, agent, sample_catalyst):
        """Test explanation for Phase 2 trial."""
        sample_catalyst["phase"] = "Phase 2"

        explanation = agent.explain_trial(sample_catalyst, "what_does_trial_test")

        assert "Phase 2" in explanation

    def test_find_similar_catalysts(self, agent, sample_catalyst):
        """Test finding similar catalysts (Phase 1 returns empty)."""
        similar = agent.find_similar_catalysts(sample_catalyst)

        # Phase 1: Should return empty list
        assert isinstance(similar, list)
        assert len(similar) == 0

    def test_get_available_questions(self, agent):
        """Test getting available questions."""
        questions = agent.get_available_questions()

        assert isinstance(questions, list)
        assert len(questions) == 4

        for question in questions:
            assert "type" in question
            assert "label" in question
            assert "icon" in question
            assert "category" in question

    def test_no_statistics_in_any_explanation(self, agent, sample_catalyst):
        """Unsourced percentages must not creep back into the templates."""
        for phase in ["Phase 2", "Phase 3"]:
            for question in agent.get_available_questions():
                explanation = agent.explain_trial(
                    {**sample_catalyst, "phase": phase}, question["type"]
                )
                assert "%" not in explanation

    @pytest.mark.parametrize("missing", [None, float("nan"), pd.NaT, "2026-05"])
    def test_unusable_values_do_not_crash(self, agent, sample_catalyst, missing):
        """Every question should survive missing or malformed data."""
        sample_catalyst["completion_date"] = missing
        if not isinstance(missing, str):
            sample_catalyst.update(market_cap=missing, enrollment=missing)
        for question in agent.get_available_questions():
            assert agent.explain_trial(sample_catalyst, question["type"])

    def test_disclaimer_in_all_explanations(self, agent, sample_catalyst):
        """Test that disclaimer appears in all explanations."""
        question_types = [
            "what_does_trial_test",
            "why_completion_important",
            "market_cap_impact",
            "enrollment_significance",
        ]

        for q_type in question_types:
            explanation = agent.explain_trial(sample_catalyst, q_type)
            assert "Disclaimer" in explanation
            assert "not financial advice" in explanation


class TestTherapeuticAreas:
    """Test therapeutic area classification."""

    def test_classify_therapeutic_area_oncology(self):
        """Test oncology classification."""
        condition = "Advanced Non-Small Cell Lung Cancer"
        area = classify_therapeutic_area(condition)
        assert area == "oncology"

    def test_classify_therapeutic_area_rare_disease(self):
        """Test rare disease classification."""
        condition = "Rare Genetic Disorder"
        area = classify_therapeutic_area(condition)
        assert area == "rare_disease"

    def test_classify_therapeutic_area_neurology(self):
        """Test neurology classification."""
        condition = "Alzheimer's Disease"
        area = classify_therapeutic_area(condition)
        assert area == "neurology"

    def test_classify_therapeutic_area_default(self):
        """Test default classification for unknown condition."""
        condition = "Some Unknown Disease"
        area = classify_therapeutic_area(condition)
        assert area == "default"

    def test_classify_therapeutic_area_empty(self):
        """Test classification with empty string."""
        area = classify_therapeutic_area("")
        assert area == "default"


class TestExplanationQuality:
    """Test explanation quality and content."""

    @pytest.fixture
    def agent(self):
        """Create an ExplainerAgent instance."""
        return ExplainerAgent()

    @pytest.fixture
    def oncology_catalyst(self):
        """Create oncology catalyst for testing."""
        return {
            "ticker": "ONCO",
            "phase": "Phase 3",
            "condition": "Metastatic Melanoma",
            "completion_date": date.today() + timedelta(days=45),
            "market_cap": 2_500_000_000,  # $2.5B
            "enrollment": 800,
        }

    def test_explanation_length(self, agent, oncology_catalyst):
        """Test that explanations are appropriate length (2-3 paragraphs)."""
        explanation = agent.explain_trial(oncology_catalyst, "what_does_trial_test")

        # Should be at least 50 words and less than 500 words
        word_count = len(explanation.split())
        assert 50 <= word_count <= 500

    def test_explanation_contains_specific_data(self, agent, oncology_catalyst):
        """Test that explanations reference specific catalyst data."""
        explanation = agent.explain_trial(oncology_catalyst, "enrollment_significance")

        # Should mention the actual enrollment number
        assert "800" in explanation

    def test_explanation_no_markdown_errors(self, agent, oncology_catalyst):
        """Test that explanations have valid markdown formatting."""
        explanation = agent.explain_trial(oncology_catalyst, "what_does_trial_test")

        # Check for balanced markdown formatting
        assert explanation.count("**") % 2 == 0  # Bold markers should be paired
        assert explanation.count("*") % 2 == 0  # Italic markers should be paired

    def test_phase_2_vs_phase_3_differences(self, agent):
        """Test that Phase 2 and Phase 3 explanations are different."""
        catalyst_p2 = {
            "ticker": "TEST",
            "phase": "Phase 2",
            "condition": "Cancer",
            "completion_date": date.today() + timedelta(days=60),
            "market_cap": 1_000_000_000,
        }

        catalyst_p3 = catalyst_p2.copy()
        catalyst_p3["phase"] = "Phase 3"

        explanation_p2 = agent.explain_trial(catalyst_p2, "what_does_trial_test")
        explanation_p3 = agent.explain_trial(catalyst_p3, "what_does_trial_test")

        # Explanations should be different for different phases
        assert explanation_p2 != explanation_p3
        assert "Phase 2" in explanation_p2
        assert "Phase 3" in explanation_p3
