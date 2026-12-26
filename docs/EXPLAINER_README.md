# AI Explainer Component

A rule-based AI assistant that explains clinical trial catalysts in plain English without requiring LLM API calls.

## Quick Start

```python
from agents.explainer_agent import ExplainerAgent
from datetime import date, timedelta

# Create agent
agent = ExplainerAgent()

# Prepare catalyst data
catalyst = {
    "ticker": "BGNE",
    "phase": "Phase 3",
    "condition": "Advanced Non-Small Cell Lung Cancer",
    "completion_date": date.today() + timedelta(days=60),
    "market_cap": 1_500_000_000,  # $1.5B
    "enrollment": 450,
}

# Get explanation
explanation = agent.explain_trial(catalyst, "why_completion_important")
print(explanation)
```

## Available Question Types

| Question Type | Description | Example Use Case |
|--------------|-------------|------------------|
| `what_does_trial_test` | Explains trial purpose and phase | New users learning about a trial |
| `why_completion_important` | Explains what the completion date means | Understanding why dates matter |
| `market_cap_impact` | Explains how company size relates to risk | Risk assessment |
| `enrollment_significance` | Explains patient count implications | Trial quality evaluation |

## UI Integration

### Streamlit Full View

```python
from ui.explainer import render_explainer

# In your Streamlit app
catalyst_data = {...}  # Your catalyst dictionary
user_tier = "starter"  # or "pro"

render_explainer(catalyst_data, user_tier)
```

### Streamlit Compact View (Sidebar)

```python
from ui.explainer import render_explainer_compact

# Show limited questions (e.g., in sidebar)
render_explainer_compact(catalyst_data, max_questions=3)
```

### Detail Page

```python
from ui import show_catalyst_detail

# Full detail page with tabs
show_catalyst_detail(catalyst_data, user_tier="starter")
```

## Catalyst Data Format

The explainer expects a dictionary with the following keys:

```python
{
    # Required fields
    "ticker": str,          # Stock ticker symbol
    "phase": str,           # "Phase 2" or "Phase 3"
    "condition": str,       # Medical condition/indication

    # Recommended fields
    "completion_date": date,  # Expected completion date
    "market_cap": float,      # Market cap in dollars
    "sponsor": str,           # Company name

    # Optional fields
    "enrollment": int,        # Number of patients
    "nct_id": str,           # ClinicalTrials.gov ID
    "current_price": float,   # Stock price
    "status": str,           # Trial status
    "title": str,            # Full trial title
}
```

## No Unsourced Statistics

The explainer does not quote success rates, expected price moves, typical trial
sizes or entry timing. Earlier versions did, but the figures had not been checked
against a source. Add a figure only with a verified citation.

## Testing

Run the test suite:

```bash
pytest tests/test_explainer_agent.py -v
```

**Test coverage:**
- ✅ All 4 question types
- ✅ Edge cases (missing data, invalid dates)
- ✅ Explanation quality (length, formatting)
- ✅ Disclaimer presence

## API Reference

### ExplainerAgent

```python
class ExplainerAgent:
    def explain_trial(
        self,
        catalyst: Dict[str, Any],
        question_type: str
    ) -> str:
        """Generate explanation for a question about the catalyst.

        Args:
            catalyst: Trial and stock data
            question_type: One of the 4 available question types

        Returns:
            Formatted explanation with disclaimer
        """

    def find_similar_catalysts(
        self,
        catalyst: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Find similar historical catalysts.

        Note: Returns empty list in Phase 1.
        Will be implemented with database in Phase 2.
        """

    def get_available_questions(self) -> List[Dict[str, str]]:
        """Get list of available question types.

        Returns:
            [
                {
                    "type": "what_does_trial_test",
                    "label": "What does this trial test?",
                    "icon": "💡",
                    "category": "basics"
                },
                ...
            ]
        """
```

### UI Functions

```python
def render_explainer(
    catalyst: Dict[str, Any],
    user_tier: str = "starter"
) -> None:
    """Render full explainer UI with all questions."""

def render_explainer_compact(
    catalyst: Dict[str, Any],
    max_questions: int = 3
) -> None:
    """Render compact explainer with limited questions."""

def show_catalyst_detail(
    catalyst_data: Dict[str, Any],
    user_tier: str = "starter"
) -> None:
    """Show full catalyst detail page with tabs."""
```

## Features by Tier

### Starter Tier (Included)
✅ 4 pre-written question types
✅ Therapeutic area classification
✅ Basic action buttons (Watchlist, Alerts)

### Pro Tier (Upgrade)
🔒 Claude-powered custom questions
🔒 Historical catalyst comparisons
🔒 View similar catalysts
🔒 Sentiment analysis integration
🔒 Early alert notifications
🔒 Price target predictions

## Data Sources

- **Trial data:** the catalyst's own ClinicalTrials.gov fields
- **Therapeutic classification:** keyword mapping in `src/utils/therapeutic_areas.py`

## Compliance

✅ **Educational only** - All responses include disclaimer
✅ **No financial advice** - Clear positioning as learning tool
✅ **Privacy friendly** - No user data sent to external services
✅ **Offline capable** - No API dependencies

## Roadmap

### Phase 1 (Current) ✅
- Rule-based explanations
- 4 question types
- Streamlit UI components

### Phase 2 (Q1 2025)
- Claude API integration for custom questions
- Historical catalyst database (Supabase)
- Real outcome tracking
- Sentiment analysis

### Phase 3 (Q2 2025)
- Backtesting framework
- Portfolio optimization
- Risk-adjusted position sizing
- Email/SMS alerts

## Support

For issues or questions:
1. Check this README
2. Review `/docs/explainer_integration_example.py` for examples
3. Run tests: `pytest tests/test_explainer_agent.py`
4. Check implementation summary: `EXPLAINER_IMPLEMENTATION_SUMMARY.md`

## License

Part of the Biotech Run-Up Radar project. See main project LICENSE.
