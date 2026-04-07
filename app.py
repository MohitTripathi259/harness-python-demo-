# app.py
# This is the Flask REST API that Harness CI will build and test on every git push.
# Harness runs the test suite defined in tests/test_app.py against this app
# and blocks merges if any test fails — giving you a safety net automatically.

from flask import Flask, jsonify, request

app = Flask(__name__)

# In-memory data store — starter items loaded at startup.
# In a real app this would be a database; for learning Harness CI, simplicity is fine.
_items = [
    {"id": 1, "name": "Aspirin", "description": "Pain reliever and fever reducer"},
    {"id": 2, "name": "Ibuprofen", "description": "Anti-inflammatory pain reliever"},
    {"id": 3, "name": "Paracetamol", "description": "Mild pain reliever and antipyretic"},
]
_next_id = 4  # tracks the next available id


@app.route("/health", methods=["GET"])
def health():
    """
    Health check endpoint.
    Harness CD health checks (and monitoring tools) call this to verify the
    container is running correctly after deployment.
    Returns 200 with a JSON body so automated checks can parse the version.
    """
    return jsonify({"status": "ok", "version": "1.0.0"}), 200


@app.route("/items", methods=["GET"])
def list_items():
    """
    Return all items in the in-memory store.
    The 'count' field lets callers know how many items exist without
    having to measure the array themselves — useful for pagination later.
    """
    return jsonify({"items": _items, "count": len(_items)}), 200


@app.route("/items/<int:item_id>", methods=["GET"])
def get_item(item_id):
    """
    Return a single item by id.
    Returns 404 with a machine-readable error body when the id is unknown —
    important so Harness CD smoke tests can distinguish 'item missing' from
    'service is down'.
    """
    item = next((i for i in _items if i["id"] == item_id), None)
    if item is None:
        return jsonify({"error": "not found"}), 404
    return jsonify(item), 200


@app.route("/items", methods=["POST"])
def create_item():
    """
    Add a new item to the in-memory store.
    Expects JSON body: {"name": "..."}.
    Returns 201 Created with the full new item so the caller knows the
    server-assigned id — a REST best practice.
    """
    global _next_id

    body = request.get_json(silent=True)
    if not body or "name" not in body:
        return jsonify({"error": "request body must include 'name'"}), 400

    new_item = {
        "id": _next_id,
        "name": body["name"],
        "description": body.get("description", ""),
    }
    _items.append(new_item)
    _next_id += 1

    return jsonify(new_item), 201


if __name__ == "__main__":
    # debug=True auto-reloads on file changes during local development.
    # In production (Docker / Harness CD), a proper WSGI server like gunicorn
    # would replace this — but for the CI learning exercise, Flask's built-in
    # server is perfectly fine.
    app.run(host="0.0.0.0", port=5000, debug=True)
