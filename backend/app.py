import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_cors import CORS

from db import get_db_connection, init_db


ENV_PATH = Path(__file__).with_name(".env")
load_dotenv(ENV_PATH)


def serialize_item(item):
    serialized = dict(item)
    if serialized.get("created_at"):
        serialized["created_at"] = serialized["created_at"].isoformat()
    return serialized


def validate_item_payload(payload):
    if payload is None:
        return "Request body must be valid JSON."

    title = payload.get("title", "")
    description = payload.get("description", "")

    if not isinstance(title, str) or not title.strip():
        return "Title is required."

    if len(title.strip()) > 120:
        return "Title must be 120 characters or fewer."

    if description is None:
        description = ""

    if not isinstance(description, str):
        return "Description must be a string."

    if len(description.strip()) > 1000:
        return "Description must be 1000 characters or fewer."

    return None


def create_app():
    app = Flask(__name__)
    CORS(app, resources={r"/*": {"origins": os.getenv("CORS_ORIGIN", "*")}})

    try:
        init_db()
    except Exception as exc:
        app.logger.warning("Database initialization skipped: %s", exc)

    @app.get("/items")
    def get_items():
        try:
            with get_db_connection() as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        SELECT id, title, description, completed, created_at
                        FROM items
                        ORDER BY created_at DESC, id DESC
                        """
                    )
                    items = [serialize_item(item) for item in cursor.fetchall()]

            return jsonify({"items": items}), 200
        except Exception as exc:
            app.logger.exception("Failed to fetch items")
            return jsonify({"error": "Failed to fetch items", "details": str(exc)}), 500

    @app.post("/items")
    def create_item():
        payload = request.get_json(silent=True)
        validation_error = validate_item_payload(payload)

        if validation_error:
            return jsonify({"error": validation_error}), 400

        title = payload["title"].strip()
        description = payload.get("description", "")
        description = description.strip() if isinstance(description, str) else ""

        try:
            with get_db_connection() as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        INSERT INTO items (title, description)
                        VALUES (%s, %s)
                        RETURNING id, title, description, completed, created_at
                        """,
                        (title, description),
                    )
                    item = serialize_item(cursor.fetchone())
                connection.commit()

            return jsonify({"message": "Item created successfully", "item": item}), 201
        except Exception as exc:
            app.logger.exception("Failed to create item")
            return jsonify({"error": "Failed to create item", "details": str(exc)}), 500

    @app.patch("/items/<int:item_id>/complete")
    def complete_item(item_id):
        try:
            with get_db_connection() as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        UPDATE items
                        SET completed = TRUE
                        WHERE id = %s
                        RETURNING id, title, description, completed, created_at
                        """,
                        (item_id,),
                    )
                    updated_item = cursor.fetchone()
                connection.commit()

            if not updated_item:
                return jsonify({"error": "Item not found"}), 404

            return jsonify({"message": "Item marked as completed", "item": serialize_item(updated_item)}), 200
        except Exception as exc:
            app.logger.exception("Failed to mark item as completed")
            return jsonify({"error": "Failed to mark item as completed", "details": str(exc)}), 500

    @app.delete("/items/<int:item_id>")
    def delete_item(item_id):
        try:
            with get_db_connection() as connection:
                with connection.cursor() as cursor:
                    cursor.execute("DELETE FROM items WHERE id = %s RETURNING id", (item_id,))
                    deleted_item = cursor.fetchone()
                connection.commit()

            if not deleted_item:
                return jsonify({"error": "Item not found"}), 404

            return jsonify({"message": "Item deleted successfully"}), 200
        except Exception as exc:
            app.logger.exception("Failed to delete item")
            return jsonify({"error": "Failed to delete item", "details": str(exc)}), 500

    @app.get("/")
    def index():
        return jsonify({"message": "Todo API is running"}), 200

    @app.get("/healthz")
    def healthz():
        return jsonify({"status": "ok"}), 200

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5001")))
