# OddsCheck - Sports Betting Analyzer

A real-time sports analytics platform that tracks team performance based on betting odds and expected win probabilities using Machine Learning.

## Tech Stack

- **Backend**: Python, Flask, SQLAlchemy, Scikit-Learn
- **Frontend**: React, Axios
- **Database**: PostgreSQL (configurable to SQLite)
- **ML**: Scikit-Learn (Random Forest Classifier)

## Features

- ✅ Fetch live odds from The Odds API
- ✅ Store and manage odds data in PostgreSQL/SQLite
- ✅ Update match results dynamically
- ✅ Analyze expected vs actual wins
- ✅ Train ML model to predict match outcomes
- ✅ RESTful API with Flask
- ✅ Modern React frontend with real-time updates
- ✅ CORS enabled for development

## Project Structure

```
Oddscheck/
├── main.py                 # Flask backend with API endpoints
├── ml_model.py            # Machine Learning model implementation
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables
├── frontend/              # React frontend
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── services/      # API service (Axios)
│   │   ├── App.jsx        # Main app component
│   │   └── App.css        # Styling
│   └── package.json       # Node dependencies
└── README.md              # This file
```

## Setup Instructions

### Prerequisites

- Python 3.11+
- Node.js 22+
- PostgreSQL (optional - SQLite works by default)

### Backend Setup

1. **Create virtual environment**:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # Windows
   # or
   source .venv/bin/activate  # Mac/Linux
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**:
   - Edit `.env` file
   - Add your Odds API key: `ODDS_API_KEY=your_key_here`
   - Configure database:
     - For SQLite: `DATABASE_URL=sqlite:///oddscheck.db`
     - For PostgreSQL: `DATABASE_URL=postgresql://user:password@localhost:5432/oddscheck`

4. **Run Flask server**:
   ```bash
   python main.py
   ```
   Server runs at: http://localhost:5000

### Frontend Setup

1. **Navigate to frontend directory**:
   ```bash
   cd frontend
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Run React dev server**:
   ```bash
   npm run dev
   ```
   App runs at: http://localhost:3000

## API Endpoints

### Odds Management
- `GET /` - Homepage (served by Flask)
- `GET /fetch_odds` - Fetch real odds from API
- `GET /fetch_odds?mock=true` - Use mock data for testing

### Results & Analysis
- `POST /update_results` - Update match results
  ```json
  {
    "team": "Team Name",
    "opponent": "Opponent Name",
    "result": true
  }
  ```
- `GET /analyze` - Analyze expected vs actual wins

### Machine Learning
- `POST /train_model` - Train ML model on historical data
- `POST /predict` - Make predictions
  ```json
  {
    "odds": [
      {
        "implied_probability": 0.4,
        "odds_value": 2.5
      }
    ]
  }
  ```
- `GET /model_metrics` - Get model performance metrics

## Usage Guide

### 1. Add Odds Data
- Click "Use Mock Data" to add sample odds
- Or click "Fetch Real Odds" with a valid API key

### 2. Add Match Results
- Fill in team name, opponent, and result (Win/Loss)
- Submit to store in database

### 3. Analyze Performance
- Click "Analyze Expected vs Actual"
- View comparison of expected wins vs actual wins
- See difference metrics

### 4. Train ML Model
- Click "Train Model" in ML Metrics section
- Requires at least 10 data points
- View accuracy, precision, recall, and F1 scores

### 5. View Model Metrics
- Click "Get Metrics" to see current model performance
- View feature importance
- See prediction accuracy

## PostgreSQL Setup (Optional)

If you want to use PostgreSQL instead of SQLite:

1. **Install PostgreSQL**
2. **Create database**:
   ```sql
   CREATE DATABASE oddscheck;
   ```
3. **Update .env**:
   ```
   DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/oddscheck
   ```

## Development

### Backend Development
- Flask runs in debug mode with auto-reload
- CORS enabled for React frontend
- SQLAlchemy handles database migrations automatically

### Frontend Development
- Vite provides hot module replacement (HMR)
- Axios configured to proxy requests to Flask backend
- Component-based architecture

## Building for Production

### Backend
```bash
# Use production WSGI server
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 main:app
```

### Frontend
```bash
cd frontend
npm run build
```
- Build output goes to `frontend/dist/`
- Serve static files from Flask or use a CDN

## Troubleshooting

### API Key Issues
- Get a free API key at https://the-odds-api.com
- Use mock data for testing without API key

### Database Connection
- Ensure PostgreSQL is running if using it
- Check DATABASE_URL in .env file
- SQLite works without any setup

### CORS Errors
- Ensure both Flask (5000) and React (3000) servers are running
- Check CORS is enabled in main.py

### Port Conflicts
- Change Flask port in main.py: `app.run(port=YOUR_PORT)`
- Change React port in frontend/vite.config.js

## Resume Description

> **OddsCheck** (Nov. 2023 - Jan. 2024)
> Python, Flask, PostgreSQL, React, Scikit-Learn
>
> • Developed a real-time sports analytics platform that tracks team performance based on betting odds and expected win probabilities.
> • Built a Flask backend with PostgreSQL and SQLAlchemy to store odds, match results, and analytics data.
> • Integrated Scikit-Learn to compare actual wins vs. expected wins based on betting probabilities.
> • Created a React frontend with Axios to display live data, odds analysis, and allow user input for match results.
> • Implemented RESTful APIs to fetch live odds, analyze trends, and update match results dynamically.

## License

MIT License - Feel free to use for your portfolio or learning purposes.

## Author

Built with ❤️ as a portfolio project demonstrating full-stack development with ML integration.
