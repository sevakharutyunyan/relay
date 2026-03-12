"""ReviewerCrew — reviews code against the plan using DeepWiki for doc verification."""

from __future__ import annotations

from typing import List, Literal

from crewai import Agent, Crew, Process, Task
from crewai.agents.agent_builder.base_agent import BaseAgent
from crewai.project import CrewBase, agent, crew, task
from crewai_tools import DirectoryReadTool, FileReadTool
from pydantic import BaseModel


class ReviewVerdict(BaseModel):
    verdict: Literal["approved", "revise"]
    feedback: str


@CrewBase
class ReviewerCrew:
    """Single-agent crew: reviewer checks code against plan + library docs."""

    agents: List[BaseAgent]
    tasks: List[Task]
    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    # Injected from Flow before crew().kickoff()
    deepwiki_tools: list = []

    @agent
    def reviewer(self) -> Agent:
        return Agent(
            config=self.agents_config["reviewer"],  # type: ignore[index]
            tools=[FileReadTool(), DirectoryReadTool(), *self.deepwiki_tools],
            verbose=True,
        )

    @task
    def review_task(self) -> Task:
        return Task(
            config=self.tasks_config["review_task"],  # type: ignore[index]
            output_pydantic=ReviewVerdict,
        )

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
