"""
Event handling logic for analytics service.
Manages event ingestion, storage, and aggregation.
"""
import json
from datetime import datetime
from typing import Dict, List, Any
from collections import defaultdict
import threading


class EventStore:
    """Mock PostgreSQL event store using in-memory storage."""

    def __init__(self):
        self.events = []
        self.lock = threading.Lock()
        self._initialize_storage()

    def _initialize_storage(self):
        """Initialize the mock storage structure."""
        self.events_by_player = defaultdict(list)
        self.events_by_type = defaultdict(list)
        self.metrics = defaultdict(int)

    def ingest_event(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Ingest a gameplay event.

        Args:
            event_data: Dictionary containing event information

        Returns:
            Dictionary with event ID and status
        """
        with self.lock:
            # Add timestamp if not provided
            if 'timestamp' not in event_data:
                event_data['timestamp'] = datetime.utcnow().isoformat()

            # Generate event ID
            event_id = len(self.events) + 1
            event_data['event_id'] = event_id

            # Store event
            self.events.append(event_data)

            # Index by player
            if 'player_id' in event_data:
                self.events_by_player[event_data['player_id']].append(event_data)

            # Index by event type
            if 'event_type' in event_data:
                self.events_by_type[event_data['event_type']].append(event_data)
                self.metrics[f"event_type_{event_data['event_type']}"] += 1

            # Update general metrics
            self.metrics['total_events'] += 1

            return {
                'event_id': event_id,
                'status': 'ingested',
                'timestamp': event_data['timestamp']
            }

    def get_metrics(self) -> Dict[str, Any]:
        """
        Get aggregated metrics.

        Returns:
            Dictionary containing aggregated metrics
        """
        with self.lock:
            return {
                'total_events': self.metrics['total_events'],
                'unique_players': len(self.events_by_player),
                'event_types': {
                    k.replace('event_type_', ''): v
                    for k, v in self.metrics.items()
                    if k.startswith('event_type_')
                },
                'last_updated': datetime.utcnow().isoformat()
            }

    def get_player_stats(self, player_id: str) -> Dict[str, Any]:
        """
        Get statistics for a specific player.

        Args:
            player_id: The player's ID

        Returns:
            Dictionary containing player statistics
        """
        with self.lock:
            player_events = self.events_by_player.get(player_id, [])

            if not player_events:
                return {
                    'player_id': player_id,
                    'found': False,
                    'message': 'No events found for this player'
                }

            # Aggregate player statistics
            event_counts = defaultdict(int)
            for event in player_events:
                if 'event_type' in event:
                    event_counts[event['event_type']] += 1

            return {
                'player_id': player_id,
                'found': True,
                'total_events': len(player_events),
                'event_breakdown': dict(event_counts),
                'first_event': player_events[0]['timestamp'],
                'last_event': player_events[-1]['timestamp'],
                'recent_events': player_events[-5:]  # Last 5 events
            }

    def get_all_events(self, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get all events with optional limit.

        Args:
            limit: Maximum number of events to return

        Returns:
            List of events
        """
        with self.lock:
            return self.events[-limit:]


# Supported event types
SUPPORTED_EVENT_TYPES = [
    'sea_split_attempt',
    'character_moved',
    'crossing_attempt',
    'crossing_success',
    'crossing_failure',
    'game_started',
    'game_completed',
    'hint_requested',
    'player_joined'
]


def validate_event(event_data: Dict[str, Any]) -> tuple[bool, str]:
    """
    Validate event data.

    Args:
        event_data: Event data to validate

    Returns:
        Tuple of (is_valid, error_message)
    """
    # Check required fields
    if 'event_type' not in event_data:
        return False, "Missing required field: event_type"

    # Validate event type
    event_type = event_data['event_type']
    if event_type not in SUPPORTED_EVENT_TYPES:
        return False, f"Unsupported event type: {event_type}"

    # Check for player_id (optional but recommended)
    if 'player_id' not in event_data:
        # This is a warning, not an error
        pass

    return True, ""
