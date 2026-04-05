# Analytics Service

Analytics microservice for the Exodus Rush game. Collects and logs gameplay events, metrics, and user actions.

## Overview

The Analytics Service is a Python Flask-based microservice that ingests gameplay events, stores them in memory (mocking PostgreSQL), and provides aggregated metrics and player statistics.

## Technology Stack

- **Language:** Python 3.11
- **Framework:** Flask
- **WSGI Server:** Gunicorn
- **Port:** 8084
- **Storage:** In-memory (mocking PostgreSQL)

## API Endpoints

### Health Check
```
GET /health
```
Returns service health status.

**Response:**
```json
{
  "status": "healthy",
  "service": "analytics-service",
  "version": "1.0.0"
}
```

### Log Event
```
POST /event
```
Log a gameplay event.

**Request Body:**
```json
{
  "event_type": "sea_split_attempt",
  "player_id": "player123",
  "data": {
    "additional": "event data"
  }
}
```

**Response:**
```json
{
  "event_id": 1,
  "status": "ingested",
  "timestamp": "2026-04-05T10:30:00.000000"
}
```

### Get Metrics
```
GET /metrics
```
Retrieve aggregated metrics across all players.

**Response:**
```json
{
  "total_events": 150,
  "unique_players": 25,
  "event_types": {
    "sea_split_attempt": 45,
    "character_moved": 80,
    "crossing_attempt": 25
  },
  "last_updated": "2026-04-05T10:35:00.000000"
}
```

### Get Player Statistics
```
GET /player/:playerId/stats
```
Get statistics for a specific player.

**Response:**
```json
{
  "player_id": "player123",
  "found": true,
  "total_events": 12,
  "event_breakdown": {
    "sea_split_attempt": 5,
    "character_moved": 7
  },
  "first_event": "2026-04-05T10:00:00.000000",
  "last_event": "2026-04-05T10:30:00.000000",
  "recent_events": [...]
}
```

### Get Events (Debug)
```
GET /events?limit=100
```
Get recent events for debugging/monitoring.

### Get Supported Event Types
```
GET /event-types
```
Get list of supported event types.

## Supported Event Types

- `sea_split_attempt` - Player attempts to split the sea
- `character_moved` - Character movement event
- `crossing_attempt` - Player attempts to cross
- `crossing_success` - Successful crossing
- `crossing_failure` - Failed crossing
- `game_started` - Game session started
- `game_completed` - Game session completed
- `hint_requested` - Player requested a hint
- `player_joined` - Player joined the game

## Local Development

### Prerequisites
- Python 3.11+
- pip

### Setup
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the service
python app.py
```

The service will start on `http://localhost:8084`.

### Testing
```bash
# Health check
curl http://localhost:8084/health

# Log an event
curl -X POST http://localhost:8084/event \
  -H "Content-Type: application/json" \
  -d '{
    "event_type": "sea_split_attempt",
    "player_id": "test_player",
    "data": {"attempt": 1}
  }'

# Get metrics
curl http://localhost:8084/metrics

# Get player stats
curl http://localhost:8084/player/test_player/stats
```

## Docker

### Build
```bash
docker build -t stealthymcstelath/exodus-rush-analytics-service:latest .
```

### Run
```bash
docker run -p 8084:8084 stealthymcstelath/exodus-rush-analytics-service:latest
```

## Kubernetes Deployment

### Deploy
```bash
# Apply deployment (2 replicas)
kubectl apply -f k8s/deployment.yaml

# Apply service
kubectl apply -f k8s/service.yaml

# Check status
kubectl get pods -l app=analytics-service
kubectl get svc analytics-service
```

### Access Service
```bash
# Port forward for local access
kubectl port-forward svc/analytics-service 8084:8084

# Test
curl http://localhost:8084/health
```

## Architecture

### Event Store
The service uses an in-memory `EventStore` class that mocks PostgreSQL storage:
- Thread-safe event ingestion
- Indexed by player ID and event type
- Automatic metrics aggregation
- Support for concurrent requests

### Event Validation
All events are validated before ingestion:
- Required field: `event_type`
- Event type must be in supported list
- Optional but recommended: `player_id`

### Async Processing
The service uses Gunicorn with multiple workers and threads for async event ingestion:
- 4 workers
- 2 threads per worker
- 60-second timeout

## Configuration

Environment variables:
- `PORT` - Service port (default: 8084)
- `DEBUG` - Enable debug mode (default: false)

## Security

- Non-root user in Docker container
- CORS enabled for cross-origin requests
- Input validation on all endpoints
- Thread-safe data structures

## Monitoring

- Health check endpoint at `/health`
- Kubernetes liveness and readiness probes
- Structured logging with timestamps
- Resource limits defined in deployment

## Future Enhancements

- Real PostgreSQL integration
- Event streaming to Kafka/RabbitMQ
- Advanced analytics and dashboards
- Event replay capabilities
- Data retention policies
- Authentication/authorization

## License

MIT
