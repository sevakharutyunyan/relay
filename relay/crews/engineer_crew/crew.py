"""EngineerCrew — implements code and runs tests in the cloned workspace."""

from __future__ import annotations

from typing import List

from crewai import Agent, Crew, Process, Task
from crewai.agents.agent_builder.base_agent import BaseAgent
from crewai.project import CrewBase, agent, crew, task
from crewai_tools import DirectoryReadTool, FileReadTool, FileWriterTool


@CrewBase
class EngineerCrew:
    """Two-agent crew: engineer writes code, qa_engineer runs setup + tests."""

    agents: List[BaseAgent]
    tasks: List[Task]
    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    # Injected from Flow before crew().kickoff()
    shell_tools: list = []

    @agent
    def engineer(self) -> Agent:
        return Agent(
            config=self.agents_config["engineer"],  # type: ignore[index]
            tools=[FileReadTool(), FileWriterTool(), DirectoryReadTool()],
            verbose=True,
        )

    @agent
    def qa_engineer(self) -> Agent:
        return Agent(
            config=self.agents_config["qa_engineer"],  # type: ignore[index]
            tools=list(self.shell_tools),
            verbose=True,
        )

    @task
    def coding_task(self) -> Task:
        return Task(config=self.tasks_config["coding_task"])  # type: ignore[index]

    @task
    def testing_task(self) -> Task:
        return Task(
            config=self.tasks_config["testing_task"],  # type: ignore[index]
            context=[self.coding_task()],  # type: ignore[misc]
        )

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
