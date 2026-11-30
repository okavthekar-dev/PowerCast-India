from flask import Flask, jsonify, request, render_template
from forecast_engine import refresh_data_if_changed

from forecast_engine import (
    get_available_states,
    forecast_state_demand,
    get_history,
    get_forecast_metadata
)


app = Flask(__name__)

# AUTOMATIC DATA REFRESH BEFORE API REQUESTS

@app.before_request
def refresh_production_data():

    if request.path in (
        "/api/history",
        "/api/metadata",
        "/api/forecast"
    ):

        try:

            refresh_data_if_changed()

        except Exception:

            app.logger.exception(
                "Production data refresh failed."
            )

            return jsonify({
                "error": "Production data refresh failed."
            }), 503

# HOME

@app.get("/")
def home():

    return render_template("index.html")


# HEALTH

@app.get("/api/health")
def health():

    return jsonify({
        "status": "ok"
    })


# STATES

@app.get("/api/states")
def states():

    return jsonify({
        "states": get_available_states()
    })


# METADATA

@app.get("/api/metadata")
def metadata():

    state = request.args.get("state")

    if not state:
        return jsonify({
            "error": "state parameter is required"
        }), 400

    try:

        return jsonify(
            get_forecast_metadata(state)
        )

    except ValueError as e:

        return jsonify({
            "error": str(e)
        }), 400


# HISTORY

@app.get("/api/history")
def history():

    state = request.args.get("state")

    days = request.args.get(
        "days",
        default=30,
        type=int
    )

    if not state:
        return jsonify({
            "error": "state parameter is required"
        }), 400

    if days < 1 or days > 3650:
        return jsonify({
            "error": "days must be between 1 and 3650"
        }), 400

    try:

        data = get_history(
            state,
            days
        )

        return jsonify({
            "state": state,
            "days": days,
            "history": data
        })

    except ValueError as e:

        return jsonify({
            "error": str(e)
        }), 400


# FORECAST

@app.post("/api/forecast")
def forecast():

    payload = request.get_json(
        silent=True
    )

    if not payload:
        return jsonify({
            "error": "JSON request body is required"
        }), 400

    state = payload.get("state")
    target_date = payload.get("target_date")

    if not state:
        return jsonify({
            "error": "state is required"
        }), 400

    if not target_date:
        return jsonify({
            "error": "target_date is required"
        }), 400

    try:

        result = forecast_state_demand(
            state,
            target_date
        )

        return jsonify(result)

    except ValueError as e:

        return jsonify({
            "error": str(e)
        }), 400

    except Exception as e:

        return jsonify({
            "error": "Internal forecasting error",
            "details": str(e)
        }), 500


# RUN

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
