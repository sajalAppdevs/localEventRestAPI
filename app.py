# =========================================================
# Local Events API
# Flask + SQLAlchemy + Marshmallow + JWT (Single File)
# =========================================================

from datetime import datetime
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_marshmallow import Marshmallow
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    jwt_required,
    get_jwt_identity
)

# ---------------------------------------------------------
# 1. App Config
# ---------------------------------------------------------

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///events.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["JWT_SECRET_KEY"] = "super-secret-key"

db = SQLAlchemy(app)
ma = Marshmallow(app)
jwt = JWTManager(app)

# ---------------------------------------------------------
# 2. Models
# ---------------------------------------------------------

class User(db.Model):
    """
    App users (organizers/attendees)
    """
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)


class Event(db.Model):
    """
    Local event created by users
    """
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    location = db.Column(db.String(200), nullable=False)  # e.g., Kaliganj, Dhaka
    event_date = db.Column(db.DateTime, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)


class RSVP(db.Model):
    """
    Join/attendance table (many users ↔ many events)
    """
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    event_id = db.Column(db.Integer, db.ForeignKey("event.id"), nullable=False)

    # Prevent duplicate RSVP for same user-event
    __table_args__ = (db.UniqueConstraint('user_id', 'event_id', name='unique_rsvp'),)


# ---------------------------------------------------------
# 3. Schemas
# ---------------------------------------------------------

class UserSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = User
        load_instance = True


class EventSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Event
        load_instance = True


class RSVPSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = RSVP
        load_instance = True


user_schema = UserSchema()

event_schema = EventSchema()
events_schema = EventSchema(many=True)

rsvp_schema = RSVPSchema()
rsvps_schema = RSVPSchema(many=True)

# ---------------------------------------------------------
# 4. Auth (Register / Login)
# ---------------------------------------------------------

@app.route("/register", methods=["POST"])
def register():
    data = request.json

    user = User(
        username=data["username"],
        password=data["password"]
    )

    db.session.add(user)
    db.session.commit()

    return user_schema.jsonify(user)


@app.route("/login", methods=["POST"])
def login():
    data = request.json

    user = User.query.filter_by(
        username=data["username"],
        password=data["password"]
    ).first()

    if not user:
        return jsonify({"message": "Invalid credentials"}), 401

    # JWT subject ("sub") should be a string.
    token = create_access_token(identity=str(user.id))
    return jsonify(access_token=token)

# ---------------------------------------------------------
# 5. Create Event
# ---------------------------------------------------------

@app.route("/events", methods=["POST"])
@jwt_required()
def create_event():
    """
    Create a new local event
    """
    user_id = int(get_jwt_identity())
    data = request.json

    event = Event(
        title=data["title"],
        description=data["description"],
        location=data["location"],
        # Expect ISO format: "2026-03-20T18:00:00"
        event_date=datetime.fromisoformat(data["event_date"]),
        user_id=user_id
    )

    db.session.add(event)
    db.session.commit()

    return event_schema.jsonify(event)

# ---------------------------------------------------------
# 6. Get Events (with optional filters)
# ---------------------------------------------------------

@app.route("/events", methods=["GET"])
def get_events():
    """
    Query params:
    ?location=Kaliganj
    ?date=2026-03-20
    """
    location = request.args.get("location")
    date_str = request.args.get("date")

    query = Event.query

    if location:
        query = query.filter(Event.location == location)

    if date_str:
        # filter by date (same day)
        date_obj = datetime.fromisoformat(date_str)
        start = datetime(date_obj.year, date_obj.month, date_obj.day)
        end = datetime(date_obj.year, date_obj.month, date_obj.day, 23, 59, 59)
        query = query.filter(Event.event_date.between(start, end))

    events = query.order_by(Event.event_date.asc()).all()
    return events_schema.jsonify(events)

# ---------------------------------------------------------
# 7. Get Single Event
# ---------------------------------------------------------

@app.route("/events/<int:id>", methods=["GET"])
def get_event(id):
    event = Event.query.get_or_404(id)
    return event_schema.jsonify(event)

# ---------------------------------------------------------
# 8. Update Event (Owner Only)
# ---------------------------------------------------------

@app.route("/events/<int:id>", methods=["PUT"])
@jwt_required()
def update_event(id):
    user_id = int(get_jwt_identity())
    event = Event.query.get_or_404(id)

    if event.user_id != user_id:
        return jsonify({"message": "Unauthorized"}), 403

    data = request.json

    event.title = data["title"]
    event.description = data["description"]
    event.location = data["location"]
    event.event_date = datetime.fromisoformat(data["event_date"])

    db.session.commit()

    return event_schema.jsonify(event)

# ---------------------------------------------------------
# 9. Delete Event (Owner Only)
# ---------------------------------------------------------

@app.route("/events/<int:id>", methods=["DELETE"])
@jwt_required()
def delete_event(id):
    user_id = int(get_jwt_identity())
    event = Event.query.get_or_404(id)

    if event.user_id != user_id:
        return jsonify({"message": "Unauthorized"}), 403

    db.session.delete(event)
    db.session.commit()

    return jsonify({"message": "Event deleted"})

# ---------------------------------------------------------
# 10. RSVP (Join Event)
# ---------------------------------------------------------

@app.route("/events/<int:id>/rsvp", methods=["POST"])
@jwt_required()
def rsvp_event(id):
    user_id = int(get_jwt_identity())

    # check duplicate
    existing = RSVP.query.filter_by(user_id=user_id, event_id=id).first()
    if existing:
        return jsonify({"message": "Already joined"}), 400

    rsvp = RSVP(user_id=user_id, event_id=id)
    db.session.add(rsvp)
    db.session.commit()

    return rsvp_schema.jsonify(rsvp)

# ---------------------------------------------------------
# 11. Cancel RSVP
# ---------------------------------------------------------

@app.route("/events/<int:id>/rsvp", methods=["DELETE"])
@jwt_required()
def cancel_rsvp(id):
    user_id = int(get_jwt_identity())

    rsvp = RSVP.query.filter_by(user_id=user_id, event_id=id).first()

    if not rsvp:
        return jsonify({"message": "Not joined"}), 404

    db.session.delete(rsvp)
    db.session.commit()

    return jsonify({"message": "RSVP cancelled"})

# ---------------------------------------------------------
# 12. Get Attendees
# ---------------------------------------------------------

@app.route("/events/<int:id>/attendees", methods=["GET"])
def get_attendees(id):
    rsvps = RSVP.query.filter_by(event_id=id).all()
    return rsvps_schema.jsonify(rsvps)

# ---------------------------------------------------------
# 13. Init DB
# ---------------------------------------------------------

with app.app_context():
    db.create_all()

# ---------------------------------------------------------
# 14. Run
# ---------------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)
