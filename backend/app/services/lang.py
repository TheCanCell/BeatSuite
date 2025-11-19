from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List

from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import Runnable, RunnableLambda


def _analysis_builder(inputs: Dict[str, Any]) -> Dict[str, str]:
    metrics = inputs["metrics"]
    overrides = inputs["overrides"]
    hr = metrics.get("heart_rate")
    pain = metrics.get("pain_score")
    comfort = metrics.get("comfort_score")
    statement = (
        f"HR {hr:.0f} bpm" if isinstance(hr, (int, float)) else "HR steady"
    )
    if isinstance(pain, (int, float)):
        statement += f", pain score {pain}/10"
    if isinstance(comfort, (int, float)):
        statement += f", comfort {comfort}/5"
    if overrides:
        statement += f". Overrides: {overrides}"
    else:
        statement += ". No overrides."
    return {"analysis": statement}


@dataclass
class LangChainPlanner:
    """Wraps a LangChain runnable used to narrate Beat Suite decisions."""

    runnable: Runnable

    @classmethod
    def default(cls) -> "LangChainPlanner":
        template = PromptTemplate(
            input_variables=["analysis"],
            template=(
                "Beat Suite speaks warmly: {analysis}. "
                "Lights transition with soft gradients and music holds a slow breathing tempo."
            ),
        )
        runnable = RunnableLambda(_analysis_builder) | template
        return cls(runnable=runnable)

    async def describe_scene(self, metrics: Dict[str, Any], overrides: List[str]) -> str:
        joined = "; ".join(overrides) if overrides else ""
        result = await self.runnable.ainvoke({"metrics": metrics, "overrides": joined})
        return str(result)
