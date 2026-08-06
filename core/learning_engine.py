"""Learning, knowledge storage, and progress tracking for NeuroVerse."""

from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import json
import logging
from pathlib import Path
import re
from typing import Any, Iterable, Protocol

from core.planning_engine import Plan

logger = logging.getLogger("neuroverse.learning_engine")


class MemoryType(str, Enum):
    """The two knowledge lifetimes recognized by the Learning Engine."""

    TEMPORARY = "temporary"
    LONG_TERM = "long_term"


@dataclass(frozen=True)
class KnowledgeEntry:
    """A learned interpretation of one or more raw memories."""

    text: str
    memory_type: MemoryType
    occurrences: int = 1

    def as_dict(self) -> dict[str, object]:
        """Return a JSON-compatible representation."""
        return {
            "text": self.text,
            "memory_type": self.memory_type.value,
            "occurrences": self.occurrences,
        }


@dataclass(frozen=True)
class InterestSummary:
    """A recurring topic inferred from multiple memories."""

    topic: str
    mentions: int
    summary: str

    def as_dict(self) -> dict[str, object]:
        """Return a JSON-compatible representation."""
        return {
            "topic": self.topic,
            "mentions": self.mentions,
            "summary": self.summary,
        }


@dataclass
class ProjectProgress:
    """Persisted progress for a plan or goal."""

    goal: str
    tasks: list[dict[str, object]]
    updated_at: str

    @property
    def total_tasks(self) -> int:
        """Return the number of tasks in this project."""
        return len(self.tasks)

    @property
    def completed_tasks(self) -> int:
        """Return how many tasks have a complete status."""
        return sum(task.get("status") == "complete" for task in self.tasks)

    @property
    def status(self) -> str:
        """Return the current project status."""
        if self.total_tasks and self.completed_tasks == self.total_tasks:
            return "complete"
        return "in_progress"

    @property
    def next_action(self) -> str | None:
        """Return the first incomplete task, if one exists."""
        for task in self.tasks:
            if task.get("status") != "complete":
                title = task.get("title")
                return title if isinstance(title, str) else None
        return None

    def as_dict(self) -> dict[str, object]:
        """Return a JSON-compatible representation."""
        return {
            "goal": self.goal,
            "tasks": self.tasks,
            "total_tasks": self.total_tasks,
            "completed_tasks": self.completed_tasks,
            "status": self.status,
            "next_action": self.next_action,
            "updated_at": self.updated_at,
        }


@dataclass
class LearnedKnowledge:
    """All derived knowledge kept separately from raw memories."""

    temporary_memories: list[KnowledgeEntry] = field(default_factory=list)
    long_term_knowledge: list[KnowledgeEntry] = field(default_factory=list)
    interest_summaries: list[InterestSummary] = field(default_factory=list)
    projects: list[ProjectProgress] = field(default_factory=list)
    completed_goals: list[str] = field(default_factory=list)
    recommendations: list[str] = field(default_factory=list)
    last_updated: str = ""

    def as_dict(self) -> dict[str, object]:
        """Return a JSON-compatible snapshot for persistence or APIs."""
        return {
            "temporary_memories": [
                entry.as_dict() for entry in self.temporary_memories
            ],
            "long_term_knowledge": [
                entry.as_dict() for entry in self.long_term_knowledge
            ],
            "interest_summaries": [
                summary.as_dict() for summary in self.interest_summaries
            ],
            "projects": [project.as_dict() for project in self.projects],
            "completed_goals": self.completed_goals,
            "recommendations": self.recommendations,
            "last_updated": self.last_updated,
        }


class KnowledgeStore(Protocol):
    """Storage boundary that allows JSON to be replaced later."""

    def load(self) -> LearnedKnowledge:
        """Load learned knowledge."""

    def save(self, knowledge: LearnedKnowledge) -> None:
        """Persist learned knowledge."""


class JsonKnowledgeStore:
    """Persist learned knowledge in a dedicated JSON file."""

    def __init__(self, path: Path | None = None) -> None:
        self.path = path or Path("knowledge/learned_knowledge.json")
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def load(self) -> LearnedKnowledge:
        """Load a valid snapshot, or return an empty knowledge base."""
        if not self.path.exists():
            knowledge = LearnedKnowledge()
            self.save(knowledge)
            return knowledge

        try:
            with self.path.open("r", encoding="utf-8") as file:
                raw_data = json.load(file)
        except (OSError, json.JSONDecodeError):
            logger.warning("Could not read learned knowledge; starting fresh.")
            return LearnedKnowledge()

        return _knowledge_from_dict(raw_data)

    def save(self, knowledge: LearnedKnowledge) -> None:
        """Write learned knowledge as readable JSON."""
        with self.path.open("w", encoding="utf-8") as file:
            json.dump(knowledge.as_dict(), file, indent=2)
            file.write("\n")


class LearningEngine:
    """Learn durable patterns from memories and completed project work."""

    name = "learning"

    _TEMPORARY_MARKERS = (
        "today",
        "right now",
        "currently",
        "temporary",
        "for now",
        "this week",
        "tomorrow",
        "yesterday",
        "remind me",
        "one-time",
    )
    _LONG_TERM_MARKERS = (
        "i like ",
        "i love ",
        "i enjoy ",
        "i prefer ",
        "i am interested in ",
        "i'm interested in ",
        "my goal",
        "my name",
        "i work ",
        "i live ",
        "i am learning ",
        "i'm learning ",
    )
    _STOP_WORDS = {
        "about",
        "after",
        "again",
        "also",
        "and",
        "are",
        "been",
        "before",
        "being",
        "build",
        "can",
        "could",
        "for",
        "from",
        "have",
        "into",
        "just",
        "like",
        "love",
        "make",
        "my",
        "need",
        "our",
        "please",
        "that",
        "the",
        "this",
        "today",
        "want",
        "with",
        "work",
        "working",
        "would",
        "you",
        "your",
    }

    def __init__(self, store: KnowledgeStore | None = None) -> None:
        """Load the knowledge store and prepare the engine."""
        self.store = store or JsonKnowledgeStore()
        self.knowledge = self.store.load()

    def start(self) -> None:
        """Start the engine; learning is triggered explicitly by the app."""
        logger.info("Learning Engine ready.")

    def stop(self) -> None:
        """Persist the latest knowledge before shutdown."""
        self._save()
        logger.info("Learning Engine stopped.")

    def learn_from_memories(self, memories: Iterable[str]) -> LearnedKnowledge:
        """Classify memories, infer interests, and persist the result."""
        memory_list = [memory.strip() for memory in memories if memory.strip()]
        grouped_memories = self._group_memories(memory_list)
        temporary: list[KnowledgeEntry] = []
        long_term: list[KnowledgeEntry] = []

        for normalized_text, (original_text, occurrences) in grouped_memories.items():
            memory_type = self.classify_memory(normalized_text, occurrences)
            entry = KnowledgeEntry(original_text, memory_type, occurrences)
            if memory_type is MemoryType.LONG_TERM:
                long_term.append(entry)
            else:
                temporary.append(entry)

        self.knowledge.temporary_memories = temporary
        self.knowledge.long_term_knowledge = long_term
        self.knowledge.interest_summaries = self._summarize_interests(memory_list)
        self._refresh_recommendations()
        self._save()
        logger.info(
            "Learned from %d memories: %d temporary, %d long-term.",
            len(memory_list),
            len(temporary),
            len(long_term),
        )
        return self.knowledge

    def classify_memory(self, text: str, occurrences: int = 1) -> MemoryType:
        """Distinguish short-lived context from durable user knowledge."""
        normalized_text = text.strip().lower()
        if any(marker in normalized_text for marker in self._TEMPORARY_MARKERS):
            return MemoryType.TEMPORARY
        if occurrences >= 2 or any(
            marker in normalized_text for marker in self._LONG_TERM_MARKERS
        ):
            return MemoryType.LONG_TERM
        return MemoryType.TEMPORARY

    def track_plan(self, plan: Plan) -> ProjectProgress:
        """Persist project progress from a plan, including completed goals."""
        project = ProjectProgress(
            goal=plan.goal,
            tasks=[task.as_dict() for task in plan.tasks],
            updated_at=_timestamp(),
        )
        normalized_goal = _normalize(plan.goal)
        self.knowledge.projects = [
            existing
            for existing in self.knowledge.projects
            if _normalize(existing.goal) != normalized_goal
        ]
        self.knowledge.projects.append(project)

        if project.status == "complete":
            if not any(_normalize(goal) == normalized_goal for goal in self.knowledge.completed_goals):
                self.knowledge.completed_goals.append(plan.goal)
        else:
            self.knowledge.completed_goals = [
                goal
                for goal in self.knowledge.completed_goals
                if _normalize(goal) != normalized_goal
            ]

        self._refresh_recommendations()
        self._save()
        logger.info("Tracked project '%s' with status %s.", plan.goal, project.status)
        return project

    def recommend_next_actions(self) -> list[str]:
        """Recommend next actions from active projects and learned interests."""
        self._refresh_recommendations()
        return list(self.knowledge.recommendations)

    def get_knowledge(self) -> LearnedKnowledge:
        """Return the current derived knowledge snapshot."""
        return self.knowledge

    def _refresh_recommendations(self) -> None:
        recommendations: list[str] = []
        for project in self.knowledge.projects:
            if project.next_action:
                recommendations.append(
                    f"Continue '{project.goal}': {project.next_action}"
                )

        for goal in self.knowledge.completed_goals:
            recommendations.append(f"Review the completed goal '{goal}' and choose a follow-up.")

        for interest in self.knowledge.interest_summaries[:3]:
            recommendations.append(f"Explore more about your recurring interest: {interest.topic}.")

        if not recommendations and self.knowledge.temporary_memories:
            recommendations.append("Review temporary memories and decide what should become long-term knowledge.")
        self.knowledge.recommendations = recommendations

    def _save(self) -> None:
        self.knowledge.last_updated = _timestamp()
        self.store.save(self.knowledge)

    @staticmethod
    def _group_memories(memories: list[str]) -> dict[str, tuple[str, int]]:
        grouped: dict[str, tuple[str, int]] = {}
        for memory in memories:
            normalized = _normalize(memory)
            if normalized in grouped:
                original, occurrences = grouped[normalized]
                grouped[normalized] = (original, occurrences + 1)
            else:
                grouped[normalized] = (memory, 1)
        return grouped

    def _summarize_interests(self, memories: list[str]) -> list[InterestSummary]:
        token_mentions: Counter[str] = Counter()
        for memory in memories:
            tokens = {
                token
                for token in re.findall(r"[a-zA-Z][a-zA-Z0-9+#-]{2,}", memory.lower())
                if token not in self._STOP_WORDS
            }
            token_mentions.update(tokens)

        recurring = [
            (topic, mentions)
            for topic, mentions in token_mentions.items()
            if mentions >= 2
        ]
        recurring.sort(key=lambda item: (-item[1], item[0]))
        return [
            InterestSummary(
                topic=topic,
                mentions=mentions,
                summary=f"You have mentioned {topic} in {mentions} memories.",
            )
            for topic, mentions in recurring[:10]
        ]


def _normalize(text: str) -> str:
    """Normalize text for duplicate detection without changing display text."""
    return " ".join(text.lower().split())


def _timestamp() -> str:
    """Return a readable, sortable UTC timestamp."""
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _knowledge_from_dict(raw_data: Any) -> LearnedKnowledge:
    """Parse persisted knowledge defensively so storage never breaks the app."""
    if not isinstance(raw_data, dict):
        return LearnedKnowledge()

    return LearnedKnowledge(
        temporary_memories=_entries_from_list(raw_data.get("temporary_memories"), MemoryType.TEMPORARY),
        long_term_knowledge=_entries_from_list(raw_data.get("long_term_knowledge"), MemoryType.LONG_TERM),
        interest_summaries=_interests_from_list(raw_data.get("interest_summaries")),
        projects=_projects_from_list(raw_data.get("projects")),
        completed_goals=_strings_from_list(raw_data.get("completed_goals")),
        recommendations=_strings_from_list(raw_data.get("recommendations")),
        last_updated=raw_data.get("last_updated", "")
        if isinstance(raw_data.get("last_updated", ""), str)
        else "",
    )


def _entries_from_list(raw_entries: Any, memory_type: MemoryType) -> list[KnowledgeEntry]:
    if not isinstance(raw_entries, list):
        return []
    entries: list[KnowledgeEntry] = []
    for raw_entry in raw_entries:
        if not isinstance(raw_entry, dict) or not isinstance(raw_entry.get("text"), str):
            continue
        occurrences = raw_entry.get("occurrences", 1)
        entries.append(
            KnowledgeEntry(
                text=raw_entry["text"],
                memory_type=memory_type,
                occurrences=occurrences if isinstance(occurrences, int) else 1,
            )
        )
    return entries


def _interests_from_list(raw_interests: Any) -> list[InterestSummary]:
    if not isinstance(raw_interests, list):
        return []
    interests: list[InterestSummary] = []
    for raw_interest in raw_interests:
        if not isinstance(raw_interest, dict):
            continue
        topic = raw_interest.get("topic")
        summary = raw_interest.get("summary")
        mentions = raw_interest.get("mentions", 0)
        if isinstance(topic, str) and isinstance(summary, str) and isinstance(mentions, int):
            interests.append(InterestSummary(topic, mentions, summary))
    return interests


def _projects_from_list(raw_projects: Any) -> list[ProjectProgress]:
    if not isinstance(raw_projects, list):
        return []
    projects: list[ProjectProgress] = []
    for raw_project in raw_projects:
        if not isinstance(raw_project, dict):
            continue
        goal = raw_project.get("goal")
        tasks = raw_project.get("tasks")
        updated_at = raw_project.get("updated_at", "")
        if isinstance(goal, str) and isinstance(tasks, list) and isinstance(updated_at, str):
            valid_tasks = [task for task in tasks if isinstance(task, dict)]
            projects.append(ProjectProgress(goal, valid_tasks, updated_at))
    return projects


def _strings_from_list(values: Any) -> list[str]:
    if not isinstance(values, list):
        return []
    return [value for value in values if isinstance(value, str)]