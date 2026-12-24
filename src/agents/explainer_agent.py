"""Rule-based explainer agent for clinical trial catalysts.

Provides plain English explanations from pre-written templates and the
catalyst's own data, without LLM calls. Templates must not quote success rates,
expected price moves or entry timing unless the figure has a checked source.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Any, Dict, List, Optional


def _parse_date(value: Any) -> Optional[date]:
    """Convert a date, datetime or ISO string to a date, or None if unusable."""
    if isinstance(value, str):
        try:
            return datetime.fromisoformat(value).date()
        except ValueError:
            return None
    # NaT is a datetime instance but is not equal to itself
    if value is None or value != value:
        return None
    if isinstance(value, datetime):
        return value.date()
    return value if isinstance(value, date) else None


class ExplainerAgent:
    """Rule-based agent that explains trial implications in plain English."""

    # Disclaimer text for all explanations
    DISCLAIMER = "\n\n**Disclaimer:** This is educational information only, not financial advice. Always do your own research and consult a licensed financial advisor before making investment decisions."

    def explain_trial(self, catalyst: Dict[str, Any], question_type: str) -> str:
        """Generate explanation for a specific question about the catalyst.

        Args:
            catalyst: Dictionary containing trial data with keys:
                - ticker: Stock ticker symbol
                - phase: Trial phase ("Phase 2" or "Phase 3")
                - condition: Medical condition/indication
                - completion_date: Expected completion date
                - market_cap: Market capitalization
                - enrollment: Number of patients (optional)
                - sponsor: Company name
            question_type: Type of question being asked

        Returns:
            Plain English explanation (2-3 paragraphs)
        """
        handlers = {
            "what_does_trial_test": self._explain_trial_purpose,
            "why_completion_important": self._explain_catalyst_timing,
            "market_cap_impact": self._explain_market_cap_impact,
            "enrollment_significance": self._explain_enrollment,
        }

        handler = handlers.get(question_type)
        if not handler:
            return f"Unknown question type: {question_type}{self.DISCLAIMER}"

        explanation = handler(catalyst)
        return f"{explanation}{self.DISCLAIMER}"

    def _explain_trial_purpose(self, catalyst: Dict[str, Any]) -> str:
        """Explain what the trial is testing."""
        phase = catalyst.get("phase", "Unknown")
        condition = catalyst.get("condition", "unknown condition")
        ticker = catalyst.get("ticker", "this company")
        sponsor = catalyst.get("sponsor", ticker)

        if phase == "Phase 2":
            purpose = (
                f"This **{phase}** trial is testing whether {sponsor}'s treatment "
                f"for **{condition}** is safe and effective in a larger group of patients. "
                f"Phase 2 trials look for early signs of efficacy, help choose a dose, and "
                f"identify side effects."
            )
        elif phase == "Phase 3":
            purpose = (
                f"This **{phase}** trial is a late-stage study of {sponsor}'s "
                f"treatment for **{condition}**. Phase 3 trials test whether "
                f"the treatment works better than the current standard of care or placebo in a "
                f"larger population. Positive results can support an application for FDA "
                f"approval, but do not guarantee it."
            )
        else:
            purpose = (
                f"This trial is testing {sponsor}'s treatment for **{condition}**. "
                f"The trial aims to gather data on safety and efficacy."
            )

        context = (
            f"\n\nFor biotech traders, {phase} data readouts are major catalysts because "
            f"they can validate years of research in a single announcement. Results in "
            f"either direction can move the share price sharply as the market reassesses the "
            f"chance of eventual FDA approval."
        )

        return purpose + context

    def _explain_catalyst_timing(self, catalyst: Dict[str, Any]) -> str:
        """Explain what the completion date does and does not tell you."""
        completion_date = _parse_date(catalyst.get("completion_date"))
        phase = catalyst.get("phase", "trial")
        ticker = catalyst.get("ticker", "the stock")

        if completion_date:
            days_until = (completion_date - date.today()).days
            when = f"in **{days_until} days**" if days_until >= 0 else f"**{-days_until} days ago**"
            timing = (
                f"The listed completion date for this {phase} trial is "
                f"**{completion_date.strftime('%B %d, %Y')}** ({when})."
            )
        else:
            timing = f"No usable completion date is listed for this {phase} trial."

        meaning = (
            "\n\nThe primary completion date is when the last participant is examined or treated "
            "for the trial's main outcome. **It is not the date results are announced.** The "
            "sponsor still has to analyze the data, so a readout can come well after this date, "
            "and sponsors can revise the date itself."
        )

        risk_note = (
            f"\n\n**Why it matters:** it helps you judge when a readout for {ticker} could come. "
            f"The share price may move before or after the results, in either direction. Check "
            f"the company's own announcements for expected readout timing."
        )

        return timing + meaning + risk_note

    def _explain_market_cap_impact(self, catalyst: Dict[str, Any]) -> str:
        """Explain how company size relates to risk around a readout."""
        market_cap = catalyst.get("market_cap")
        ticker = catalyst.get("ticker", "this stock")

        if not market_cap or market_cap != market_cap or market_cap < 0:
            size_context = f"Market cap data is not available for {ticker}."
        else:
            if market_cap < 500_000_000:
                tier = "micro-cap"
            elif market_cap < 2_000_000_000:
                tier = "small-cap"
            elif market_cap < 10_000_000_000:
                tier = "mid-cap"
            else:
                tier = "large-cap"
            size_context = (
                f"With a market cap of **${market_cap / 1e9:.2f}B**, this app groups {ticker} as "
                f"a **{tier}** company."
            )

        mechanics = (
            "\n\n**Why size matters:** a smaller biotech can be more exposed to a single readout:\n"
            "1. Much of its valuation may depend on one drug candidate\n"
            "2. Its shares may trade less, so orders can move the price more\n"
            "3. It may need to raise money, which can dilute existing shareholders"
        )

        caveat = (
            "\n\nSize alone does not predict volatility or which way the price will move. The "
            "company's other programs and its cash position matter too."
        )

        return size_context + mechanics + caveat

    def _explain_enrollment(self, catalyst: Dict[str, Any]) -> str:
        """Explain what enrollment size means for trial quality."""
        enrollment = catalyst.get("enrollment")
        phase = catalyst.get("phase", "trial")

        if not enrollment or enrollment != enrollment:
            enrollment_context = f"Enrollment data is not available for this {phase} trial."
        else:
            enrollment_context = (
                f"This {phase} trial lists an enrollment of **{int(enrollment):,} patients**. For a "
                f"trial still in progress, this may be a target rather than the final count."
            )

        quality_note = (
            "\n\n**What size can tell you:** all else being equal, a larger trial can:\n"
            "1. Give more precise results\n"
            "2. Detect smaller treatment effects\n"
            "3. Provide more safety data\n\n"
            "The right size depends on the disease, the endpoint and the expected effect, so a "
            "small trial is not necessarily a weak one. Trial design, endpoint selection and "
            "patient population matter too."
        )

        return enrollment_context + quality_note

    def find_similar_catalysts(self, catalyst: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Find comparable trials based on phase, therapeutic area, and market cap.

        Note: This is a placeholder for Phase 1. In Phase 2, this will query
        a historical catalyst database.

        Args:
            catalyst: Current catalyst data

        Returns:
            List of similar historical catalysts (empty for Phase 1)
        """
        # Phase 1: Return empty list with explanation
        # Phase 2: Will query Supabase for historical catalysts
        return []

    def get_available_questions(self) -> List[Dict[str, str]]:
        """Get list of available question types.

        Returns:
            List of dictionaries with question metadata
        """
        return [
            {
                "type": "what_does_trial_test",
                "label": "What does this trial test?",
                "icon": "💡",
                "category": "basics",
            },
            {
                "type": "why_completion_important",
                "label": "Why is the completion date important?",
                "icon": "📊",
                "category": "timing",
            },
            {
                "type": "market_cap_impact",
                "label": "How does company size affect risk?",
                "icon": "💰",
                "category": "risk",
            },
            {
                "type": "enrollment_significance",
                "label": "What does enrollment size mean?",
                "icon": "👥",
                "category": "quality",
            },
        ]
