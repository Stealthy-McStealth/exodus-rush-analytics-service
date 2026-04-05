"""
Analytics Service - Flask Application
Collects and logs gameplay events, metrics, and user actions for Exodus Rush CTF.
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
from events import EventStore, validate_event, SUPPORTED_EVENT_TYPES
import os
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Initialize event store
event_store = EventStore()

# Configuration
PORT = int(os.environ.get('PORT', 8084))
DEBUG = os.environ.get('DEBUG', 'false').lower() == 'true'


@app.route('/health', methods=['GET'])
def health_check():
    """
    Health check endpoint.

    Returns:
        JSON response with service health status
    """
    return jsonify({
        'status': 'healthy',
        'service': 'analytics-service',
        'version': '1.0.0'
    }), 200


@app.route('/event', methods=['POST'])
def log_event():
    """
    Log a gameplay event.

    Expected JSON body:
    {
        "event_type": "sea_split_attempt",
        "player_id": "player123",
        "data": { ... additional event data ... }
    }

    Returns:
        JSON response with event ID and status
    """
    try:
        # Parse request data
        event_data = request.get_json()

        if not event_data:
            return jsonify({
                'error': 'No event data provided',
                'status': 'rejected'
            }), 400

        # Validate event
        is_valid, error_message = validate_event(event_data)
        if not is_valid:
            logger.warning(f"Invalid event rejected: {error_message}")
            return jsonify({
                'error': error_message,
                'status': 'rejected'
            }), 400

        # Ingest event
        result = event_store.ingest_event(event_data)
        logger.info(f"Event ingested: {result['event_id']} - {event_data.get('event_type')}")

        return jsonify(result), 201

    except Exception as e:
        logger.error(f"Error processing event: {str(e)}")
        return jsonify({
            'error': 'Internal server error',
            'status': 'error'
        }), 500


@app.route('/metrics', methods=['GET'])
def get_metrics():
    """
    Retrieve aggregated metrics.

    Returns:
        JSON response with metrics data
    """
    try:
        metrics = event_store.get_metrics()
        return jsonify(metrics), 200

    except Exception as e:
        logger.error(f"Error retrieving metrics: {str(e)}")
        return jsonify({
            'error': 'Internal server error',
            'status': 'error'
        }), 500


@app.route('/player/<player_id>/stats', methods=['GET'])
def get_player_stats(player_id):
    """
    Get player statistics.

    Args:
        player_id: Player identifier

    Returns:
        JSON response with player statistics
    """
    try:
        stats = event_store.get_player_stats(player_id)

        if not stats.get('found', False):
            return jsonify(stats), 404

        return jsonify(stats), 200

    except Exception as e:
        logger.error(f"Error retrieving player stats: {str(e)}")
        return jsonify({
            'error': 'Internal server error',
            'status': 'error'
        }), 500


@app.route('/events', methods=['GET'])
def get_events():
    """
    Get recent events (for debugging/monitoring).

    Query params:
        limit: Maximum number of events to return (default: 100)

    Returns:
        JSON response with events list
    """
    try:
        limit = request.args.get('limit', default=100, type=int)
        limit = min(limit, 1000)  # Cap at 1000

        events = event_store.get_all_events(limit=limit)

        return jsonify({
            'events': events,
            'count': len(events)
        }), 200

    except Exception as e:
        logger.error(f"Error retrieving events: {str(e)}")
        return jsonify({
            'error': 'Internal server error',
            'status': 'error'
        }), 500


@app.route('/event-types', methods=['GET'])
def get_event_types():
    """
    Get list of supported event types.

    Returns:
        JSON response with supported event types
    """
    return jsonify({
        'supported_event_types': SUPPORTED_EVENT_TYPES
    }), 200


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({
        'error': 'Endpoint not found',
        'status': 'error'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    logger.error(f"Internal server error: {str(error)}")
    return jsonify({
        'error': 'Internal server error',
        'status': 'error'
    }), 500


if __name__ == '__main__':
    logger.info(f"Starting Analytics Service on port {PORT}")
    app.run(host='0.0.0.0', port=PORT, debug=DEBUG)
