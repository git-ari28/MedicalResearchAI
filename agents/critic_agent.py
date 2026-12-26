
import json
import re

from agents.agent_utils import ask_llm


class CriticAgent:

    def run(self, question, evidence):

        prompt = f"""
You are a strict scientific quality reviewer.

Research question:
{question}

Evidence analysis:
{evidence}

Evaluate the research analysis.

Check:

1. Whether conclusions are supported by evidence.
2. Whether citations are present.
3. Whether conflicting findings are identified.
4. Whether limitations are acknowledged.
5. Whether unsupported medical claims are made.

Return ONLY valid JSON:

{{
    "approved": true,
    "score": 8,
    "feedback": "The analysis is sufficiently supported."
}}

If important issues exist, set approved to false
and explain the corrections in feedback.
"""

        response = ask_llm(prompt)

        match = re.search(
            r"\{.*\}",
            response,
            re.DOTALL
        )

        if not match:
            raise ValueError(
                "Critic returned invalid JSON."
            )

        result = json.loads(match.group())

        if not isinstance(result.get("approved"), bool):
            raise ValueError("Invalid approval status.")

        score = result.get("score")

        if not isinstance(score, int) or not 0 <= score <= 10:
            raise ValueError("Invalid critic score.")

        return result


critic_agent = CriticAgent()
