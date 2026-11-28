
import os
from datetime import datetime
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
CORS(app)

os.makedirs("instance", exist_ok=True)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///wanderwise.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class Trip(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    destination = db.Column(db.String(150), nullable=False)
    start_date = db.Column(db.String(30))
    end_date = db.Column(db.String(30))
    budget = db.Column(db.Float, default=0)
    notes = db.Column(db.Text, default="")

    activities = db.relationship(
        "Activity", backref="trip",
        cascade="all, delete-orphan"
    )

    places = db.relationship(
        "Destination", backref="trip",
        cascade="all, delete-orphan"
    )


class Activity(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    trip_id = db.Column(db.Integer, db.ForeignKey("trip.id"))
    title = db.Column(db.String(150), nullable=False)
    date = db.Column(db.String(30))
    time = db.Column(db.String(20))
    description = db.Column(db.Text, default="")
    estimated_cost = db.Column(db.Float, default=0)
    actual_cost = db.Column(db.Float, default=0)


class Destination(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    trip_id = db.Column(db.Integer, db.ForeignKey("trip.id"))
    name = db.Column(db.String(150), nullable=False)
    location = db.Column(db.String(200))
    rating = db.Column(db.Float, default=0)
    notes = db.Column(db.Text, default="")
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)


def trip_data(trip):
    estimated = sum(a.estimated_cost or 0 for a in trip.activities)
    actual = sum(a.actual_cost or 0 for a in trip.activities)

    return {
        "id": trip.id,
        "name": trip.name,
        "destination": trip.destination,
        "start_date": trip.start_date,
        "end_date": trip.end_date,
        "budget": trip.budget,
        "notes": trip.notes,
        "estimated_total": estimated,
        "actual_total": actual,
        "budget_used": round(actual / trip.budget * 100, 2)
            if trip.budget > 0 else 0,
        "activities": [
            {
                "id": a.id,
                "title": a.title,
                "date": a.date,
                "time": a.time,
                "description": a.description,
                "estimated_cost": a.estimated_cost,
                "actual_cost": a.actual_cost
            } for a in trip.activities
        ],
        "destinations": [
            {
                "id": p.id,
                "name": p.name,
                "location": p.location,
                "rating": p.rating,
                "notes": p.notes,
                "latitude": p.latitude,
                "longitude": p.longitude
            } for p in trip.places
        ]
    }


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "success", "message": "WanderWise API running"})


@app.route("/api/trips", methods=["GET"])
def get_trips():
    trips = Trip.query.order_by(Trip.id.desc()).all()
    return jsonify([trip_data(t) for t in trips])


@app.route("/api/trips", methods=["POST"])
def create_trip():
    data = request.get_json() or {}

    if not data.get("name") or not data.get("destination"):
        return jsonify({"error": "Trip name and destination are required"}), 400

    try:
        budget = float(data.get("budget", 0))
        if budget < 0:
            raise ValueError()
    except (ValueError, TypeError):
        return jsonify({"error": "Budget must be a non-negative number"}), 400

    trip = Trip(
        name=data["name"],
        destination=data["destination"],
        start_date=data.get("start_date", ""),
        end_date=data.get("end_date", ""),
        budget=budget,
        notes=data.get("notes", "")
    )

    db.session.add(trip)
    db.session.commit()

    return jsonify(trip_data(trip)), 201


@app.route("/api/trips/<int:trip_id>", methods=["GET"])
def get_trip(trip_id):
    trip = db.session.get(Trip, trip_id)
    if not trip:
        return jsonify({"error": "Trip not found"}), 404
    return jsonify(trip_data(trip))


@app.route("/api/trips/<int:trip_id>", methods=["PUT"])
def update_trip(trip_id):
    trip = db.session.get(Trip, trip_id)
    if not trip:
        return jsonify({"error": "Trip not found"}), 404

    data = request.get_json() or {}

    for field in ["name", "destination", "start_date", "end_date", "notes"]:
        if field in data:
            setattr(trip, field, data[field])

    if "budget" in data:
        try:
            budget = float(data["budget"])
            if budget < 0:
                raise ValueError()
            trip.budget = budget
        except (ValueError, TypeError):
            return jsonify({"error": "Invalid budget"}), 400

    db.session.commit()
    return jsonify(trip_data(trip))


@app.route("/api/trips/<int:trip_id>", methods=["DELETE"])
def delete_trip(trip_id):
    trip = db.session.get(Trip, trip_id)
    if not trip:
        return jsonify({"error": "Trip not found"}), 404

    db.session.delete(trip)
    db.session.commit()
    return jsonify({"message": "Trip deleted successfully"})


@app.route("/api/trips/<int:trip_id>/activities", methods=["POST"])
def add_activity(trip_id):
    trip = db.session.get(Trip, trip_id)
    if not trip:
        return jsonify({"error": "Trip not found"}), 404

    data = request.get_json() or {}

    if not data.get("title"):
        return jsonify({"error": "Activity title is required"}), 400

    try:
        estimated = float(data.get("estimated_cost", 0))
        actual = float(data.get("actual_cost", 0))
        if estimated < 0 or actual < 0:
            raise ValueError()
    except (ValueError, TypeError):
        return jsonify({"error": "Costs must be non-negative numbers"}), 400

    activity = Activity(
        trip_id=trip_id,
        title=data["title"],
        date=data.get("date", ""),
        time=data.get("time", ""),
        description=data.get("description", ""),
        estimated_cost=estimated,
        actual_cost=actual
    )

    db.session.add(activity)
    db.session.commit()

    return jsonify(trip_data(trip)), 201


@app.route("/api/activities/<int:activity_id>", methods=["PUT"])
def update_activity(activity_id):
    activity = db.session.get(Activity, activity_id)
    if not activity:
        return jsonify({"error": "Activity not found"}), 404

    data = request.get_json() or {}

    for field in ["title", "date", "time", "description"]:
        if field in data:
            setattr(activity, field, data[field])

    for field in ["estimated_cost", "actual_cost"]:
        if field in data:
            try:
                value = float(data[field])
                if value < 0:
                    raise ValueError()
                setattr(activity, field, value)
            except (ValueError, TypeError):
                return jsonify({"error": f"Invalid {field}"}), 400

    db.session.commit()
    return jsonify(trip_data(activity.trip))


@app.route("/api/activities/<int:activity_id>", methods=["DELETE"])
def delete_activity(activity_id):
    activity = db.session.get(Activity, activity_id)
    if not activity:
        return jsonify({"error": "Activity not found"}), 404

    db.session.delete(activity)
    db.session.commit()
    return jsonify({"message": "Activity deleted successfully"})


@app.route("/api/trips/<int:trip_id>/destinations", methods=["POST"])
def add_destination(trip_id):
    trip = db.session.get(Trip, trip_id)
    if not trip:
        return jsonify({"error": "Trip not found"}), 404

    data = request.get_json() or {}

    if not data.get("name"):
        return jsonify({"error": "Destination name is required"}), 400

    place = Destination(
        trip_id=trip_id,
        name=data["name"],
        location=data.get("location", ""),
        rating=data.get("rating", 0),
        notes=data.get("notes", ""),
        latitude=data.get("latitude"),
        longitude=data.get("longitude")
    )

    db.session.add(place)
    db.session.commit()

    return jsonify(trip_data(trip)), 201


with app.app_context():
    db.create_all()
    
@app.route("/")
def home():
    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True, port=5000)

