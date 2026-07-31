"""Pet-care knowledge base + retrieval - the RAG feature of PawPal+.

This is the "retrieval" step of retrieval-augmented generation. Before the
scheduler decides anything, it looks up the care rule for each task from
``knowledge/pet_care_rules.json`` (e.g. "give heartworm pill with food",
"keep thyroid med 4h from calcium", "don't bathe within 48h of flea
treatment"). The scheduler then *acts on* what is retrieved - moving doses,
spacing them apart, and raising safety flags - so the knowledge base changes
the plan rather than just being printed next to it.
"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from pawpal_system import Task

logger = logging.getLogger("pawpal.kb")

DEFAULT_KB_PATH = Path(__file__).resolve().parent / "knowledge" / "pet_care_rules.json"


@dataclass
class CareRule:
    """One retrieved care rule correlated to a task type."""

    key: str
    display: str
    note: str
    with_food: bool = False
    empty_stomach: bool = False
    min_spacing_hours: int = 0
    interactions: Tuple[str, ...] = ()
    severity: str = "mild"       # "mild" | "moderate" | "severe"


class CareKnowledgeBase:
    """Loads care rules and answers retrieval queries against them."""

    def __init__(self, rules: Dict[str, CareRule]):
        self._rules = rules

    @classmethod
    def load(cls, path: Path | str = DEFAULT_KB_PATH) -> "CareKnowledgeBase":
        """Read the JSON knowledge store into typed ``CareRule`` objects."""
        path = Path(path)
        with open(path, encoding="utf-8") as f:
            raw = json.load(f)
        rules = {k: cls._to_rule(k, v) for k, v in raw.get("care_rules", {}).items()}
        logger.info("Loaded pet-care knowledge base: %d rules from %s", len(rules), path)
        return cls(rules)

    @staticmethod
    def _to_rule(key: str, v: dict) -> CareRule:
        return CareRule(
            key=key,
            display=v.get("display", key.replace("_", " ").title()),
            note=v.get("note", ""),
            with_food=bool(v.get("with_food", False)),
            empty_stomach=bool(v.get("empty_stomach", False)),
            min_spacing_hours=int(v.get("min_spacing_hours", 0)),
            interactions=tuple(v.get("interactions", ())),
            severity=v.get("severity", "mild"),
        )

    def retrieve(self, task: Task) -> Optional[CareRule]:
        """Retrieve the care rule for one task (the core RAG lookup).

        Returns ``None`` when the task has no care_key or the key is unknown -
        both are logged and handled as "no guidance found".
        """
        if not task.care_key:
            return None
        rule = self._rules.get(task.care_key.lower())
        if rule is None:
            logger.warning("No care rule retrieved for task %r (care_key=%r)",
                           task.type, task.care_key)
        else:
            logger.info("Retrieved care rule for %r -> %s", task.type, rule.key)
        return rule

    def find_interactions(self, tasks: List[Task]) -> List[Tuple[Task, Task, CareRule]]:
        """Retrieve every interacting pair among the given tasks."""
        pairs: List[Tuple[Task, Task, CareRule]] = []
        keyed = [t for t in tasks if t.care_key]
        for i, a in enumerate(keyed):
            rule_a = self.retrieve(a)
            if rule_a is None:
                continue
            interactions_lower = {x.lower() for x in rule_a.interactions}
            for b in keyed[i + 1:]:
                if b.care_key.lower() in interactions_lower:
                    logger.info("Interaction retrieved: %s <-> %s (%s)",
                                a.care_key, b.care_key, rule_a.severity)
                    pairs.append((a, b, rule_a))
        return pairs

    def known_keys(self) -> List[str]:
        return sorted(self._rules.keys())

    def available_rules(self) -> List[Tuple[str, str]]:
        """Return a sorted list of (key, display_name) pairs for the UI."""
        return [
            (rule.key, rule.display)
            for rule in sorted(self._rules.values(), key=lambda item: item.display.lower())
        ]
