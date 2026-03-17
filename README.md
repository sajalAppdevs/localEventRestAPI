# Local Events API

A simple REST API for managing local events, built with Flask, SQLAlchemy, Marshmallow, and JWT authentication.

This project allows users to:

- Register and log in
- Create, update, and delete events
- Browse events with optional filters
- RSVP to events
- Cancel RSVPs
- View event attendees

The application is implemented in a single file, [app.py](/abs/path/g:/ArtificialIntelligenceProject/localEventRestAPI/app.py), and uses SQLite for storage.

## Features

- JWT-based authentication for protected routes
- Event CRUD operations
- Owner-only update and delete permissions
- RSVP support with duplicate prevention
- Filter events by location and date
- SQLite database with automatic table creation on startup

## Tech Stack

- Python
- Flask
- Flask-SQLAlchemy
- Flask-Marshmallow
- Flask-JWT-Extended
- SQLite

## Project Structure

```text
localEventRestAPI/
|-- app.py
|-- instance/
|   `-- events.db
`-- README.md
```

## Requirements

- Python 3.10+ recommended
- `pip`

Install these Python packages:

```bash
pip install flask flask-sqlalchemy flask-marshmallow marshmallow-sqlalchemy flask-jwt-extended
```

## Setup and Run

1. Clone or open the project folder.
2. Create and activate a virtual environment.
3. Install dependencies.
4. Run the Flask app.

### Windows PowerShell

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install flask flask-sqlalchemy flask-marshmallow marshmallow-sqlalchemy flask-jwt-extended
python app.py
```

### Default Local URL

When the app starts, Flask usually runs at:

```text
http://127.0.0.1:5000
```

## Database

This project uses SQLite with the following configuration:

```python
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///events.db"
```

The database tables are created automatically when the app starts:

```python
with app.app_context():
    db.create_all()
```

## Authentication

Protected endpoints require a JWT access token.

### Auth Flow

1. Register a user with `POST /register`
2. Log in with `POST /login`
3. Copy the returned `access_token`
4. Send the token in the `Authorization` header:

```text
Authorization: Bearer <your_token>
```

## API Endpoints

Base URL:

```text
http://127.0.0.1:5000
```

### 1. Register User

**Endpoint**

```http
POST /register
```

**Request Body**

```json
{
  "username": "alice",
  "password": "123456"
}
```

**Success Response**

```json
{
  "id": 1,
  "username": "alice",
  "password": "123456"
}
```

### 2. Login

**Endpoint**

```http
POST /login
```

**Request Body**

```json
{
  "username": "alice",
  "password": "123456"
}
```

**Success Response**

```json
{
  "access_token": "your-jwt-token"
}
```

**Failure Response**

```json
{
  "message": "Invalid credentials"
}
```

### 3. Create Event

**Endpoint**

```http
POST /events
```

**Auth Required**

Yes

**Request Body**

```json
{
  "title": "Local Music Festival",
  "description": "An evening of live music and food.",
  "location": "Kaliganj, Dhaka",
  "event_date": "2026-03-20T18:00:00"
}
```

**Success Response**

```json
{
  "id": 1,
  "title": "Local Music Festival",
  "description": "An evening of live music and food.",
  "location": "Kaliganj, Dhaka",
  "event_date": "2026-03-20T18:00:00",
  "created_at": "2026-03-17T17:00:00",
  "user_id": 1
}
```

### 4. Get All Events

**Endpoint**

```http
GET /events
```

**Optional Query Parameters**

- `location`
- `date` in `YYYY-MM-DD` format

**Examples**

```http
GET /events?location=Kaliganj, Dhaka
GET /events?date=2026-03-20
GET /events?location=Kaliganj, Dhaka&date=2026-03-20
```

### 5. Get Single Event

**Endpoint**

```http
GET /events/<id>
```

**Example**

```http
GET /events/1
```

### 6. Update Event

**Endpoint**

```http
PUT /events/<id>
```

**Auth Required**

Yes

**Rule**

Only the event owner can update the event.

**Request Body**

```json
{
  "title": "Updated Festival",
  "description": "Updated details",
  "location": "Dhaka",
  "event_date": "2026-03-21T19:00:00"
}
```

**Unauthorized Response**

```json
{
  "message": "Unauthorized"
}
```

### 7. Delete Event

**Endpoint**

```http
DELETE /events/<id>
```

**Auth Required**

Yes

**Rule**

Only the event owner can delete the event.

**Success Response**

```json
{
  "message": "Event deleted"
}
```

### 8. RSVP to Event

**Endpoint**

```http
POST /events/<id>/rsvp
```

**Auth Required**

Yes

**Success Response**

```json
{
  "id": 1,
  "user_id": 1,
  "event_id": 1
}
```

**Duplicate RSVP Response**

```json
{
  "message": "Already joined"
}
```

### 9. Cancel RSVP

**Endpoint**

```http
DELETE /events/<id>/rsvp
```

**Auth Required**

Yes

**Success Response**

```json
{
  "message": "RSVP cancelled"
}
```

**Not Joined Response**

```json
{
  "message": "Not joined"
}
```

### 10. Get Event Attendees

**Endpoint**

```http
GET /events/<id>/attendees
```

**Description**

Returns RSVP records for the given event.

**Example Response**

```json
[
  {
    "id": 1,
    "user_id": 1,
    "event_id": 1
  }
]
```

## Using Postman

### Register

- Method: `POST`
- URL: `http://127.0.0.1:5000/register`
- Body type: `raw` -> `JSON`

```json
{
  "username": "alice",
  "password": "123456"
}
```

### Login

- Method: `POST`
- URL: `http://127.0.0.1:5000/login`
- Body type: `raw` -> `JSON`

```json
{
  "username": "alice",
  "password": "123456"
}
```

Copy the `access_token` from the response.

### Access Protected Routes

For routes like `POST /events`, `PUT /events/<id>`, `DELETE /events/<id>`, and RSVP endpoints:

- Open the `Authorization` tab in Postman
- Select `Bearer Token`
- Paste the JWT token

You can also manually add this header:

```text
Authorization: Bearer <your_token>
```

## Example cURL Requests

### Register

```bash
curl -X POST http://127.0.0.1:5000/register ^
  -H "Content-Type: application/json" ^
  -d "{\"username\":\"alice\",\"password\":\"123456\"}"
```

### Login

```bash
curl -X POST http://127.0.0.1:5000/login ^
  -H "Content-Type: application/json" ^
  -d "{\"username\":\"alice\",\"password\":\"123456\"}"
```

### Create Event

```bash
curl -X POST http://127.0.0.1:5000/events ^
  -H "Content-Type: application/json" ^
  -H "Authorization: Bearer YOUR_TOKEN" ^
  -d "{\"title\":\"Tech Meetup\",\"description\":\"Community event\",\"location\":\"Dhaka\",\"event_date\":\"2026-03-20T18:00:00\"}"
```

## Data Models

### User

- `id`: Integer, primary key
- `username`: String, unique, required
- `password`: String, required

### Event

- `id`: Integer, primary key
- `title`: String, required
- `description`: Text, required
- `location`: String, required
- `event_date`: DateTime, required
- `created_at`: DateTime, auto-generated
- `user_id`: Integer, foreign key to `User`

### RSVP

- `id`: Integer, primary key
- `user_id`: Integer, foreign key to `User`
- `event_id`: Integer, foreign key to `Event`
- Unique constraint on `user_id + event_id`

## Current Limitations

This project works as a learning-friendly API, but it still has a few production-level limitations:

- Passwords are stored in plain text
- The JWT secret key is hard-coded
- There is no input validation for missing or malformed JSON fields
- There is no pagination for large event lists
- The attendee endpoint returns RSVP rows, not expanded user profiles
- There is no `.env` configuration yet

## Recommended Improvements

- Hash passwords with `werkzeug.security`
- Move secrets and config into environment variables
- Add request validation with Marshmallow schemas
- Add error handlers for invalid dates and bad requests
- Split the single-file app into modules
- Add tests for auth, event ownership, and RSVP behavior
- Add a `requirements.txt`

## Troubleshooting

### `Subject must be a string`

If you previously got this JWT error, log in again and use a fresh token. The app now creates JWT identities as strings and converts them back to integers for database operations.

### `401 Unauthorized`

- Make sure you are sending `Authorization: Bearer <token>`
- Make sure the token is copied correctly
- Make sure you are calling `/login` first

### `403 Unauthorized`

This happens when a logged-in user tries to update or delete an event they do not own.

### `404 Not Found`

This usually means the event or RSVP record does not exist.

## License

This project currently does not include a license file. Add one if you plan to share or publish the project.
