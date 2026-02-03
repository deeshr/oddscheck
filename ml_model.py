import pickle
import os
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import pandas as pd
import numpy as np

MODEL_PATH = 'odds_model.pkl'

class OddsPredictor:
    """Machine Learning model for predicting match outcomes based on odds."""

    def __init__(self):
        self.model = None
        self.is_trained = False
        self.load_model()

    def load_model(self):
        """Load the trained model from disk if it exists."""
        if os.path.exists(MODEL_PATH):
            try:
                with open(MODEL_PATH, 'rb') as f:
                    self.model = pickle.load(f)
                    self.is_trained = True
                    print("Model loaded successfully")
            except Exception as e:
                print(f"Error loading model: {e}")
                self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        else:
            self.model = RandomForestClassifier(n_estimators=100, random_state=42)

    def save_model(self):
        """Save the trained model to disk."""
        try:
            with open(MODEL_PATH, 'wb') as f:
                pickle.dump(self.model, f)
            print("Model saved successfully")
        except Exception as e:
            print(f"Error saving model: {e}")

    def prepare_features(self, odds_data, results_data=None):
        """
        Prepare features for training or prediction.

        Features:
        - implied_probability: The bookmaker's implied win probability
        - odds_value: The decimal odds value
        - inverse_odds: 1/odds (same as implied probability but kept for feature importance)
        """
        # Convert to DataFrame if not already
        if not isinstance(odds_data, pd.DataFrame):
            odds_df = pd.DataFrame(odds_data)
        else:
            odds_df = odds_data.copy()

        # Create features
        X = odds_df[['implied_probability', 'odds_value']].copy()
        X['inverse_odds'] = 1 / X['odds_value']
        X['odds_squared'] = X['odds_value'] ** 2
        X['prob_squared'] = X['implied_probability'] ** 2

        if results_data is not None:
            if not isinstance(results_data, pd.DataFrame):
                results_df = pd.DataFrame(results_data)
            else:
                results_df = results_data.copy()

            y = results_df['result'].astype(int)
            return X, y

        return X

    def train(self, odds_data, results_data):
        """
        Train the model on historical odds and results data.

        Args:
            odds_data: List of dicts or DataFrame with odds information
            results_data: List of dicts or DataFrame with match results

        Returns:
            dict: Training metrics (accuracy, precision, recall, f1)
        """
        if len(odds_data) < 10:
            raise ValueError("Need at least 10 data points to train the model")

        # Prepare features and labels
        X, y = self.prepare_features(odds_data, results_data)

        # Split data for validation
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )

        # Train the model
        self.model.fit(X_train, y_train)
        self.is_trained = True

        # Make predictions on test set
        y_pred = self.model.predict(X_test)

        # Calculate metrics
        metrics = {
            'accuracy': float(accuracy_score(y_test, y_pred)),
            'precision': float(precision_score(y_test, y_pred, zero_division=0)),
            'recall': float(recall_score(y_test, y_pred, zero_division=0)),
            'f1_score': float(f1_score(y_test, y_pred, zero_division=0)),
            'train_size': len(X_train),
            'test_size': len(X_test)
        }

        # Save the model
        self.save_model()

        return metrics

    def predict(self, odds_data):
        """
        Predict match outcomes based on odds.

        Args:
            odds_data: List of dicts or DataFrame with odds information

        Returns:
            list: Predicted outcomes (0 = loss, 1 = win) with probabilities
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")

        X = self.prepare_features(odds_data)

        # Get predictions and probabilities
        predictions = self.model.predict(X)
        probabilities = self.model.predict_proba(X)

        results = []
        for i, pred in enumerate(predictions):
            results.append({
                'prediction': int(pred),
                'confidence': float(probabilities[i][pred]),
                'win_probability': float(probabilities[i][1]),
                'loss_probability': float(probabilities[i][0])
            })

        return results

    def get_feature_importance(self):
        """Get feature importance from the trained model."""
        if not self.is_trained or not hasattr(self.model, 'feature_importances_'):
            return None

        feature_names = ['implied_probability', 'odds_value', 'inverse_odds',
                        'odds_squared', 'prob_squared']
        importances = self.model.feature_importances_

        return {
            name: float(importance)
            for name, importance in zip(feature_names, importances)
        }

# Global predictor instance
predictor = OddsPredictor()
