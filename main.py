from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sklearn.linear_model import LogisticRegression
import requests
import pandas as pd
import datetime
import os
from dotenv import load_dotenv
from ml_model import predictor

# Load environment variables
load_dotenv()

# Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

# Database setup - Configurable between SQLite and PostgreSQL
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///oddscheck.db')
engine = create_engine(DATABASE_URL)
Base = declarative_base()
Session = sessionmaker(bind=engine)
session = Session()

# Define database models
class Odds(Base):
    __tablename__ = 'odds'
    id = Column(Integer, primary_key=True)
    team = Column(String)
    implied_probability = Column(Float)
    odds_value = Column(Float)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

class Results(Base):
    __tablename__ = 'results'
    id = Column(Integer, primary_key=True)
    team = Column(String)
    opponent = Column(String)
    result = Column(Boolean)  # True for win, False for loss
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

Base.metadata.create_all(engine)

# Load pre-trained ML model (for simplicity, using LogisticRegression)
model = LogisticRegression()
# Load or train the model here. Example: model.fit(X_train, y_train)

@app.route('/')
def home():
    """Homepage for the odds checker app."""
    return render_template('index.html')

@app.route('/fetch_odds', methods=['GET'])
def fetch_odds():
    """Fetch live odds from an API or use mock data."""
    try:
        # Check if we should use mock data
        use_mock = request.args.get('mock', 'false').lower() == 'true'

        if use_mock:
            # Mock data for testing
            mock_games = [
                {"team": "Los Angeles Lakers", "odds_value": 2.5},
                {"team": "Boston Celtics", "odds_value": 1.8},
                {"team": "Golden State Warriors", "odds_value": 3.2},
                {"team": "Duke Blue Devils", "odds_value": 2.1},
                {"team": "Kentucky Wildcats", "odds_value": 1.5},
            ]

            for game in mock_games:
                team = game['team']
                odds_value = game['odds_value']
                implied_prob = 1 / odds_value

                new_odds = Odds(team=team, implied_probability=implied_prob, odds_value=odds_value)
                session.add(new_odds)
                session.commit()

            return jsonify({"message": f"Mock odds fetched successfully! {len(mock_games)} games added."}), 200

        # Try real API - Sports Game Odds
        api_url = "https://api.sportsgameodds.com/v2/events"
        api_key = os.getenv('ODDS_API_KEY')
        params = {
            "apiKey": api_key,
            "leagueID": "NBA,NCAAB",  # NBA and College Basketball
            "oddsAvailable": "true"
        }
        response = requests.get(api_url, params=params)

        if response.status_code == 200:
            data = response.json()

            # Check if data exists and has events
            if not data or 'data' not in data or not data['data']:
                return jsonify({"message": "No games available at the moment"}), 200

            events = data['data']
            count = 0

            for event in events[:10]:  # Limit to first 10 events
                # Parse Sports Game Odds API response structure
                try:
                    # Extract team names from nested structure
                    teams = event.get('teams', {})
                    home_team = teams.get('home', {}).get('names', {}).get('long', 'Unknown')
                    away_team = teams.get('away', {}).get('names', {}).get('long', 'Unknown')

                    # Get odds - look for moneyline markets
                    odds_obj = event.get('odds', {})

                    # Find home moneyline (key contains 'ml' and 'home')
                    for odd_key, odd_data in odds_obj.items():
                        if 'ml' in odd_key and 'home' in odd_key:
                            home_ml_str = odd_data.get('bookOdds', odd_data.get('fairOdds'))
                            if home_ml_str:
                                home_ml = float(home_ml_str)
                                # Convert American odds to decimal
                                if home_ml >= 0:
                                    home_decimal = (home_ml / 100) + 1
                                else:
                                    home_decimal = (100 / abs(home_ml)) + 1

                                implied_prob = 1 / home_decimal
                                new_odds = Odds(
                                    team=home_team,
                                    implied_probability=implied_prob,
                                    odds_value=home_decimal
                                )
                                session.add(new_odds)
                                count += 1
                                break

                    # Find away moneyline
                    for odd_key, odd_data in odds_obj.items():
                        if 'ml' in odd_key and 'away' in odd_key:
                            away_ml_str = odd_data.get('bookOdds', odd_data.get('fairOdds'))
                            if away_ml_str:
                                away_ml = float(away_ml_str)
                                # Convert American odds to decimal
                                if away_ml >= 0:
                                    away_decimal = (away_ml / 100) + 1
                                else:
                                    away_decimal = (100 / abs(away_ml)) + 1

                                implied_prob = 1 / away_decimal
                                new_odds = Odds(
                                    team=away_team,
                                    implied_probability=implied_prob,
                                    odds_value=away_decimal
                                )
                                session.add(new_odds)
                                count += 1
                                break

                except Exception as parse_error:
                    print(f"Error parsing event: {parse_error}")
                    continue

            session.commit()
            return jsonify({"message": f"Odds fetched successfully! {count} teams added from {len(events[:10])} games."}), 200
        else:
            error_msg = f"API returned status {response.status_code}. Try adding '?mock=true' to use test data."
            print(f"API Error: {response.text}")
            return jsonify({"error": error_msg}), 500
    except Exception as e:
        error_msg = f"Error: {str(e)}. Try adding '?mock=true' to use test data."
        print(error_msg)
        return jsonify({"error": error_msg}), 500

@app.route('/update_results', methods=['POST'])
def update_results():
    """Update match results."""
    data = request.get_json()
    team = data['team']
    opponent = data['opponent']
    result = data['result']  # True for win, False for loss

    new_result = Results(team=team, opponent=opponent, result=result)
    session.add(new_result)
    session.commit()

    return jsonify({"message": "Result updated successfully!"}), 200

@app.route('/analyze', methods=['GET'])
def analyze():
    """Compare actual vs expected wins."""
    try:
        odds_data = session.query(Odds).all()
        results_data = session.query(Results).all()

        if not odds_data or not results_data:
            return jsonify({"message": "No data available for analysis. Add odds and results first."}), 200

        # Convert to DataFrame for analysis
        odds_df = pd.DataFrame([(o.team, o.implied_probability) for o in odds_data], columns=["Team", "ImpliedProbability"])
        results_df = pd.DataFrame([(r.team, r.result) for r in results_data], columns=["Team", "Result"])

        # Merge and calculate actual vs expected
        merged_df = pd.merge(odds_df, results_df, on="Team")
        merged_df['ExpectedWin'] = merged_df['ImpliedProbability']
        merged_df['ActualWin'] = merged_df['Result']

        # Calculate discrepancies and convert to Python native types
        analysis = {}
        for team, group in merged_df.groupby("Team"):
            analysis[team] = {
                "ExpectedWins": float(group['ExpectedWin'].sum()),
                "ActualWins": int(group['ActualWin'].sum()),
                "Difference": float(group['ActualWin'].sum() - group['ExpectedWin'].sum())
            }

        return jsonify(analysis), 200
    except Exception as e:
        return jsonify({"error": f"Analysis failed: {str(e)}"}), 500

@app.route('/train_model', methods=['POST'])
def train_model():
    """Train the ML model using historical odds and results data."""
    try:
        odds_data = session.query(Odds).all()
        results_data = session.query(Results).all()

        if not odds_data or not results_data:
            return jsonify({"error": "Need both odds and results data to train the model"}), 400

        if len(odds_data) < 10:
            return jsonify({"error": "Need at least 10 data points to train the model"}), 400

        # Prepare data
        odds_df = pd.DataFrame([{
            'team': o.team,
            'implied_probability': o.implied_probability,
            'odds_value': o.odds_value
        } for o in odds_data])

        results_df = pd.DataFrame([{
            'team': r.team,
            'result': r.result
        } for r in results_data])

        # Merge odds with results
        merged = pd.merge(odds_df, results_df, on='team')

        # Train the model
        metrics = predictor.train(
            merged[['implied_probability', 'odds_value']],
            merged[['result']]
        )

        return jsonify({
            "message": "Model trained successfully!",
            "metrics": metrics,
            "feature_importance": predictor.get_feature_importance()
        }), 200

    except Exception as e:
        return jsonify({"error": f"Training failed: {str(e)}"}), 500

@app.route('/predict', methods=['POST'])
def predict():
    """Make predictions for given odds data."""
    try:
        if not predictor.is_trained:
            return jsonify({"error": "Model must be trained before making predictions. Use /train_model first."}), 400

        data = request.get_json()
        if not data or 'odds' not in data:
            return jsonify({"error": "Request must include 'odds' array with implied_probability and odds_value"}), 400

        predictions = predictor.predict(data['odds'])

        return jsonify({
            "predictions": predictions
        }), 200

    except Exception as e:
        return jsonify({"error": f"Prediction failed: {str(e)}"}), 500

@app.route('/model_metrics', methods=['GET'])
def model_metrics():
    """Get current model performance metrics and status."""
    try:
        if not predictor.is_trained:
            return jsonify({
                "is_trained": False,
                "message": "Model has not been trained yet"
            }), 200

        # Get all data for metrics calculation
        odds_data = session.query(Odds).all()
        results_data = session.query(Results).all()

        if not odds_data or not results_data:
            return jsonify({
                "is_trained": predictor.is_trained,
                "message": "No data available for metrics",
                "feature_importance": predictor.get_feature_importance()
            }), 200

        # Prepare data for prediction
        odds_df = pd.DataFrame([{
            'team': o.team,
            'implied_probability': o.implied_probability,
            'odds_value': o.odds_value
        } for o in odds_data])

        results_df = pd.DataFrame([{
            'team': r.team,
            'result': r.result
        } for r in results_data])

        merged = pd.merge(odds_df, results_df, on='team')

        # Make predictions
        predictions = predictor.predict(merged[['implied_probability', 'odds_value']])

        # Calculate accuracy
        actual = merged['result'].tolist()
        predicted = [p['prediction'] for p in predictions]

        correct = sum(1 for a, p in zip(actual, predicted) if a == p)
        accuracy = correct / len(actual) if actual else 0

        return jsonify({
            "is_trained": True,
            "accuracy": accuracy,
            "total_predictions": len(predictions),
            "correct_predictions": correct,
            "feature_importance": predictor.get_feature_importance()
        }), 200

    except Exception as e:
        return jsonify({"error": f"Failed to get metrics: {str(e)}"}), 500

if __name__ == "__main__":
    app.run(debug=True)
