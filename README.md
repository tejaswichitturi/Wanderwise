# WanderWise – AI Travel Planner

WanderWise is a travel planning and expense management web application designed to help users organize trips, manage itineraries, and track travel budgets in one place.

## Features

- **Trip Management:** Create, view, and delete travel plans.
- **Itinerary Management:** Add activities with dates, times, and estimated costs.
- **Budget Tracking:** Monitor estimated budgets and actual travel expenses.
- **Expense Management:** Update actual costs and track budget usage.
- **AI Travel Assistant:** Get basic travel suggestions, itinerary ideas, and budget-related guidance.
- **Dashboard:** View trip statistics, total budgets, and expenses.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web framework and REST API |
| SQLite | Database |
| Flask-SQLAlchemy | Database management |
| HTML | Frontend structure |
| CSS | Styling and responsive design |
| JavaScript | Frontend interactions |
| Fetch API | Frontend-backend communication |

## Project Structure

```text
WanderWise/
│
├── app.py
├── requirements.txt
├── .gitignore
│
├── templates/
│   └── index.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   │
│   └── js/
│       └── app.js
│
└── instance/
    └── wanderwise.db
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/tejaswichitturi/Wanderwise.git
cd Wanderwise
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the application

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Check backend status |
| GET | `/api/trips` | Retrieve all trips |
| POST | `/api/trips` | Create a trip |
| GET | `/api/trips/<trip_id>` | Retrieve trip details |
| PUT | `/api/trips/<trip_id>` | Update trip details |
| DELETE | `/api/trips/<trip_id>` | Delete a trip |
| POST | `/api/trips/<trip_id>/activities` | Add an activity |
| PUT | `/api/activities/<activity_id>` | Update activity expenses |
| DELETE | `/api/activities/<activity_id>` | Delete an activity |
| POST | `/api/trips/<trip_id>/destinations` | Add a destination |

## Future Enhancements

- Integration with Google Maps API.
- AI-powered personalized itinerary generation.
- Destination recommendations.
- Weather-based travel suggestions.
- Improved itinerary optimization.

## Author

**Tejaswi Chitturi**

GitHub: https://github.com/tejaswichitturi

---

*WanderWise – Plan smarter, travel better!*
