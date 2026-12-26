
from agents.agent_utils import ask_llm


class PlannerAgent:

    def run(self, question):

        prompt = f"""
You are the research planning agent
of MediResearch AI.

Analyze the research question.

Create a research plan containing:

1. Main research topic
2. Important concepts
3. Research subquestions
4. Information to extract from papers
5. Research limitations to investigate

Do not answer the research question.

Return a clear structured research plan.

Research question:
{question}
"""

        return ask_llm(prompt)


planner_agent = PlannerAgent()
