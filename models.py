"""Data models for FeverUp scraper."""

import csv
import json
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from typing import Optional
from pathlib import Path

from config import CSV_FIELDS, OUTPUT_DIR


@dataclass
class Event:
    """Represents a single FeverUp event."""

    plan_id: str
    title: str
    venue: Optional[str] = None
    rating: Optional[str] = None
    review_count: Optional[int] = None
    price: Optional[str] = None
    original_price: Optional[str] = None
    event_url: str = ""
    image_url: Optional[str] = None
    city: str = ""
    scraped_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> dict:
        """Convert event to dictionary."""
        return asdict(self)

    def __hash__(self):
        """Hash based on plan_id for deduplication."""
        return hash(self.plan_id)

    def __eq__(self, other):
        """Equality based on plan_id."""
        if isinstance(other, Event):
            return self.plan_id == other.plan_id
        return False


class EventCollection:
    """Collection of events with deduplication and export capabilities."""

    def __init__(self):
        self._events: dict[str, Event] = {}

    def add(self, event: Event) -> bool:
        """
        Add an event to the collection.
        Returns True if event was added, False if it was a duplicate.
        """
        if event.plan_id in self._events:
            return False
        self._events[event.plan_id] = event
        return True

    def add_many(self, events: list[Event]) -> int:
        """
        Add multiple events to the collection.
        Returns the number of new events added.
        """
        added = 0
        for event in events:
            if self.add(event):
                added += 1
        return added

    @property
    def events(self) -> list[Event]:
        """Get all events as a list."""
        return list(self._events.values())

    def __len__(self) -> int:
        return len(self._events)

    def __iter__(self):
        return iter(self._events.values())

    def to_csv(self, filepath: str) -> str:
        """
        Export events to CSV file.
        Returns the filepath.
        """
        output_path = Path(filepath)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
            writer.writeheader()
            for event in self._events.values():
                row = event.to_dict()
                # Ensure all fields are present
                row = {k: row.get(k, "") for k in CSV_FIELDS}
                writer.writerow(row)

        return str(output_path)

    def to_json(self, filepath: str) -> str:
        """
        Export events to JSON file.
        Returns the filepath.
        """
        output_path = Path(filepath)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        data = {
            "total_events": len(self._events),
            "scraped_at": datetime.now(timezone.utc).isoformat(),
            "events": [event.to_dict() for event in self._events.values()]
        }

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        return str(output_path)
