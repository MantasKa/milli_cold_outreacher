"""
Performance Learning Module
Provides adaptive learning based on performance feedback and outcomes
"""
import json
import logging
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, r2_score
import redis
from config import settings

logger = logging.getLogger(__name__)

class PerformanceLearning:
    """
    Performance learning system that adapts based on outcomes and feedback
    """
    
    def __init__(self):
        self.redis_client = redis.Redis.from_url(settings.REDIS_URL)
        self.learning_models = {}
        self.performance_data = []
        self.learning_history = []
        self.feature_importance = {}
        
        # Initialize learning models
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize learning models"""
        self.learning_models = {
            "icp_quality_predictor": RandomForestRegressor(n_estimators=100, random_state=42),
            "lead_conversion_predictor": RandomForestRegressor(n_estimators=100, random_state=42),
            "engagement_predictor": LinearRegression(),
            "intent_predictor": RandomForestRegressor(n_estimators=100, random_state=42)
        }
        
        self.scalers = {
            "icp_quality_predictor": StandardScaler(),
            "lead_conversion_predictor": StandardScaler(),
            "engagement_predictor": StandardScaler(),
            "intent_predictor": StandardScaler()
        }
    
    async def record_performance(self, task_type: str, input_data: Dict[str, Any], 
                                prediction: Dict[str, Any], actual_outcome: Dict[str, Any]):
        """
        Record performance data for learning
        
        Args:
            task_type: Type of task (e.g., 'icp_generation', 'lead_scoring')
            input_data: Input data used for prediction
            prediction: Prediction made by the system
            actual_outcome: Actual outcome observed
        """
        try:
            performance_record = {
                "task_type": task_type,
                "input_data": input_data,
                "prediction": prediction,
                "actual_outcome": actual_outcome,
                "timestamp": datetime.now().isoformat(),
                "performance_metrics": self._calculate_performance_metrics(prediction, actual_outcome)
            }
            
            self.performance_data.append(performance_record)
            
            # Store in Redis for persistence
            cache_key = f"performance:{task_type}:{datetime.now().strftime('%Y%m%d')}"
            self.redis_client.lpush(cache_key, json.dumps(performance_record))
            self.redis_client.expire(cache_key, 86400 * 30)  # 30 days
            
            # Trigger learning if we have enough data
            if len(self.performance_data) % 10 == 0:
                await self._trigger_learning(task_type)
            
            logger.info(f"Recorded performance for {task_type}")
            
        except Exception as e:
            logger.error(f"Error recording performance: {str(e)}")
    
    async def _trigger_learning(self, task_type: str):
        """Trigger learning process for a specific task type"""
        try:
            # Get relevant performance data
            relevant_data = [
                record for record in self.performance_data
                if record["task_type"] == task_type
            ]
            
            if len(relevant_data) < 20:  # Need minimum data for learning
                return
            
            # Extract features and targets
            X, y = self._extract_learning_data(relevant_data, task_type)
            
            if X is None or y is None:
                return
            
            # Train model
            model = self.learning_models.get(f"{task_type}_predictor")
            scaler = self.scalers.get(f"{task_type}_predictor")
            
            if model and scaler:
                # Scale features
                X_scaled = scaler.fit_transform(X)
                
                # Train model
                model.fit(X_scaled, y)
                
                # Calculate feature importance
                if hasattr(model, 'feature_importances_'):
                    self.feature_importance[task_type] = model.feature_importances_.tolist()
                
                # Evaluate model
                y_pred = model.predict(X_scaled)
                mse = mean_squared_error(y, y_pred)
                r2 = r2_score(y, y_pred)
                
                # Record learning event
                learning_event = {
                    "task_type": task_type,
                    "timestamp": datetime.now().isoformat(),
                    "data_points": len(relevant_data),
                    "mse": mse,
                    "r2_score": r2,
                    "feature_importance": self.feature_importance.get(task_type, [])
                }
                
                self.learning_history.append(learning_event)
                
                logger.info(f"Completed learning for {task_type}: R² = {r2:.3f}, MSE = {mse:.3f}")
            
        except Exception as e:
            logger.error(f"Error in learning process: {str(e)}")
    
    def _extract_learning_data(self, performance_data: List[Dict[str, Any]], task_type: str) -> Tuple[np.ndarray, np.ndarray]:
        """Extract features and targets for learning"""
        try:
            features = []
            targets = []
            
            for record in performance_data:
                # Extract features from input data
                feature_vector = self._extract_features(record["input_data"], task_type)
                if feature_vector is not None:
                    features.append(feature_vector)
                    
                    # Extract target from actual outcome
                    target = self._extract_target(record["actual_outcome"], task_type)
                    if target is not None:
                        targets.append(target)
            
            if not features or not targets:
                return None, None
            
            return np.array(features), np.array(targets)
            
        except Exception as e:
            logger.error(f"Error extracting learning data: {str(e)}")
            return None, None
    
    def _extract_features(self, input_data: Dict[str, Any], task_type: str) -> Optional[List[float]]:
        """Extract features from input data"""
        try:
            features = []
            
            if task_type == "icp_generation":
                # Extract features for ICP generation
                features.extend([
                    len(input_data.get("description", "")),
                    len(input_data.get("industry", "")),
                    len(input_data.get("company_size", "")),
                    len(input_data.get("location", "")),
                    len(input_data.get("website", "")),
                    1 if input_data.get("description") else 0,
                    1 if input_data.get("industry") else 0,
                    1 if input_data.get("company_size") else 0,
                    1 if input_data.get("location") else 0,
                    1 if input_data.get("website") else 0
                ])
            
            elif task_type == "lead_scoring":
                # Extract features for lead scoring
                features.extend([
                    len(input_data.get("company_name", "")),
                    len(input_data.get("industry", "")),
                    len(input_data.get("description", "")),
                    input_data.get("ai_score", 0.5),
                    input_data.get("engagement_level", 0.5),
                    input_data.get("intent_signals", 0.5),
                    1 if input_data.get("company_name") else 0,
                    1 if input_data.get("industry") else 0,
                    1 if input_data.get("description") else 0
                ])
            
            elif task_type == "engagement_scoring":
                # Extract features for engagement scoring
                features.extend([
                    input_data.get("website_visits", 0),
                    input_data.get("email_opens", 0),
                    input_data.get("content_downloads", 0),
                    input_data.get("social_media_engagement", 0),
                    input_data.get("event_attendance", 0),
                    input_data.get("demo_requests", 0),
                    input_data.get("pricing_page_visits", 0)
                ])
            
            elif task_type == "intent_scoring":
                # Extract features for intent scoring
                features.extend([
                    input_data.get("pricing_page_visits", 0),
                    input_data.get("demo_requests", 0),
                    input_data.get("competitor_research", 0),
                    input_data.get("budget_questions", 0),
                    input_data.get("timeline_questions", 0),
                    input_data.get("immediate_need", 0),
                    input_data.get("deadline_pressure", 0)
                ])
            
            return features if features else None
            
        except Exception as e:
            logger.error(f"Error extracting features: {str(e)}")
            return None
    
    def _extract_target(self, actual_outcome: Dict[str, Any], task_type: str) -> Optional[float]:
        """Extract target value from actual outcome"""
        try:
            if task_type == "icp_generation":
                return actual_outcome.get("quality_score", 0.5)
            elif task_type == "lead_scoring":
                return actual_outcome.get("conversion_score", 0.5)
            elif task_type == "engagement_scoring":
                return actual_outcome.get("engagement_score", 0.5)
            elif task_type == "intent_scoring":
                return actual_outcome.get("intent_score", 0.5)
            
            return None
            
        except Exception as e:
            logger.error(f"Error extracting target: {str(e)}")
            return None
    
    def _calculate_performance_metrics(self, prediction: Dict[str, Any], actual_outcome: Dict[str, Any]) -> Dict[str, float]:
        """Calculate performance metrics"""
        try:
            metrics = {}
            
            # Extract scores
            pred_score = prediction.get("score", prediction.get("quality_score", 0.5))
            actual_score = actual_outcome.get("score", actual_outcome.get("quality_score", 0.5))
            
            # Calculate metrics
            metrics["absolute_error"] = abs(pred_score - actual_score)
            metrics["squared_error"] = (pred_score - actual_score) ** 2
            metrics["relative_error"] = abs(pred_score - actual_score) / max(actual_score, 0.01)
            
            # Calculate accuracy based on thresholds
            if abs(pred_score - actual_score) < 0.1:
                metrics["accuracy"] = 1.0
            elif abs(pred_score - actual_score) < 0.2:
                metrics["accuracy"] = 0.5
            else:
                metrics["accuracy"] = 0.0
            
            return metrics
            
        except Exception as e:
            logger.error(f"Error calculating performance metrics: {str(e)}")
            return {"absolute_error": 1.0, "squared_error": 1.0, "relative_error": 1.0, "accuracy": 0.0}
    
    async def get_performance_insights(self, task_type: str = None) -> Dict[str, Any]:
        """Get performance insights and analytics"""
        try:
            # Filter data by task type if specified
            if task_type:
                relevant_data = [
                    record for record in self.performance_data
                    if record["task_type"] == task_type
                ]
            else:
                relevant_data = self.performance_data
            
            if not relevant_data:
                return {"message": "No performance data available"}
            
            # Calculate overall metrics
            total_records = len(relevant_data)
            avg_accuracy = np.mean([record["performance_metrics"]["accuracy"] for record in relevant_data])
            avg_absolute_error = np.mean([record["performance_metrics"]["absolute_error"] for record in relevant_data])
            avg_relative_error = np.mean([record["performance_metrics"]["relative_error"] for record in relevant_data])
            
            # Calculate trend over time
            recent_data = [
                record for record in relevant_data
                if datetime.fromisoformat(record["timestamp"]) > datetime.now() - timedelta(days=7)
            ]
            
            if recent_data:
                recent_accuracy = np.mean([record["performance_metrics"]["accuracy"] for record in recent_data])
                trend = "improving" if recent_accuracy > avg_accuracy else "declining"
            else:
                trend = "stable"
            
            # Get feature importance
            feature_importance = self.feature_importance.get(task_type, []) if task_type else {}
            
            # Get learning history
            learning_events = [
                event for event in self.learning_history
                if not task_type or event["task_type"] == task_type
            ]
            
            insights = {
                "total_records": total_records,
                "average_accuracy": avg_accuracy,
                "average_absolute_error": avg_absolute_error,
                "average_relative_error": avg_relative_error,
                "performance_trend": trend,
                "feature_importance": feature_importance,
                "learning_events": len(learning_events),
                "last_learning": learning_events[-1]["timestamp"] if learning_events else None
            }
            
            return insights
            
        except Exception as e:
            logger.error(f"Error getting performance insights: {str(e)}")
            return {"error": str(e)}
    
    async def predict_performance(self, task_type: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Predict performance for given input data"""
        try:
            model = self.learning_models.get(f"{task_type}_predictor")
            scaler = self.scalers.get(f"{task_type}_predictor")
            
            if not model or not scaler:
                return {"error": f"No model available for {task_type}"}
            
            # Extract features
            features = self._extract_features(input_data, task_type)
            if features is None:
                return {"error": "Could not extract features"}
            
            # Scale features
            features_scaled = scaler.transform([features])
            
            # Make prediction
            prediction = model.predict(features_scaled)[0]
            
            # Calculate confidence based on model performance
            confidence = self._calculate_prediction_confidence(task_type, features)
            
            return {
                "predicted_score": float(prediction),
                "confidence": confidence,
                "features_used": len(features),
                "model_type": type(model).__name__
            }
            
        except Exception as e:
            logger.error(f"Error predicting performance: {str(e)}")
            return {"error": str(e)}
    
    def _calculate_prediction_confidence(self, task_type: str, features: List[float]) -> float:
        """Calculate confidence in prediction"""
        try:
            # Get recent performance data for this task type
            recent_data = [
                record for record in self.performance_data
                if record["task_type"] == task_type and
                datetime.fromisoformat(record["timestamp"]) > datetime.now() - timedelta(days=7)
            ]
            
            if not recent_data:
                return 0.5  # Default confidence
            
            # Calculate average accuracy
            avg_accuracy = np.mean([record["performance_metrics"]["accuracy"] for record in recent_data])
            
            # Adjust based on feature completeness
            feature_completeness = sum(1 for f in features if f > 0) / len(features)
            
            # Combine accuracy and completeness
            confidence = (avg_accuracy + feature_completeness) / 2
            
            return max(0.0, min(1.0, confidence))
            
        except Exception as e:
            logger.error(f"Error calculating prediction confidence: {str(e)}")
            return 0.5
    
    async def optimize_parameters(self, task_type: str) -> Dict[str, Any]:
        """Optimize model parameters based on performance data"""
        try:
            # Get relevant performance data
            relevant_data = [
                record for record in self.performance_data
                if record["task_type"] == task_type
            ]
            
            if len(relevant_data) < 50:  # Need sufficient data for optimization
                return {"message": "Insufficient data for optimization"}
            
            # Extract features and targets
            X, y = self._extract_learning_data(relevant_data, task_type)
            
            if X is None or y is None:
                return {"error": "Could not extract learning data"}
            
            # Try different model parameters
            best_score = -np.inf
            best_params = None
            
            # Test different RandomForest parameters
            if task_type in ["icp_generation", "lead_scoring", "intent_scoring"]:
                for n_estimators in [50, 100, 200]:
                    for max_depth in [5, 10, 20, None]:
                        model = RandomForestRegressor(
                            n_estimators=n_estimators,
                            max_depth=max_depth,
                            random_state=42
                        )
                        
                        # Cross-validation would be better, but for simplicity:
                        model.fit(X, y)
                        score = model.score(X, y)
                        
                        if score > best_score:
                            best_score = score
                            best_params = {
                                "n_estimators": n_estimators,
                                "max_depth": max_depth
                            }
            
            # Test different LinearRegression parameters
            elif task_type == "engagement_scoring":
                model = LinearRegression()
                model.fit(X, y)
                best_score = model.score(X, y)
                best_params = {"fit_intercept": True}
            
            # Update model with best parameters
            if best_params:
                if task_type in ["icp_generation", "lead_scoring", "intent_scoring"]:
                    self.learning_models[f"{task_type}_predictor"] = RandomForestRegressor(
                        n_estimators=best_params["n_estimators"],
                        max_depth=best_params["max_depth"],
                        random_state=42
                    )
                elif task_type == "engagement_scoring":
                    self.learning_models[f"{task_type}_predictor"] = LinearRegression(
                        fit_intercept=best_params["fit_intercept"]
                    )
                
                # Retrain with best parameters
                scaler = self.scalers[f"{task_type}_predictor"]
                X_scaled = scaler.fit_transform(X)
                self.learning_models[f"{task_type}_predictor"].fit(X_scaled, y)
                
                return {
                    "optimization_completed": True,
                    "best_score": best_score,
                    "best_params": best_params,
                    "data_points": len(relevant_data)
                }
            
            return {"error": "Could not optimize parameters"}
            
        except Exception as e:
            logger.error(f"Error optimizing parameters: {str(e)}")
            return {"error": str(e)}
    
    async def get_learning_analytics(self) -> Dict[str, Any]:
        """Get comprehensive learning analytics"""
        try:
            analytics = {
                "total_performance_records": len(self.performance_data),
                "total_learning_events": len(self.learning_history),
                "task_types": list(set(record["task_type"] for record in self.performance_data)),
                "performance_by_task": {},
                "learning_trends": {},
                "feature_importance": self.feature_importance,
                "model_performance": {}
            }
            
            # Performance by task type
            for task_type in analytics["task_types"]:
                task_data = [record for record in self.performance_data if record["task_type"] == task_type]
                if task_data:
                    analytics["performance_by_task"][task_type] = {
                        "total_records": len(task_data),
                        "average_accuracy": np.mean([record["performance_metrics"]["accuracy"] for record in task_data]),
                        "average_error": np.mean([record["performance_metrics"]["absolute_error"] for record in task_data])
                    }
            
            # Learning trends
            for learning_event in self.learning_history:
                task_type = learning_event["task_type"]
                if task_type not in analytics["learning_trends"]:
                    analytics["learning_trends"][task_type] = []
                analytics["learning_trends"][task_type].append({
                    "timestamp": learning_event["timestamp"],
                    "r2_score": learning_event["r2_score"],
                    "mse": learning_event["mse"]
                })
            
            # Model performance
            for task_type in analytics["task_types"]:
                model_name = f"{task_type}_predictor"
                if model_name in self.learning_models:
                    model = self.learning_models[model_name]
                    analytics["model_performance"][task_type] = {
                        "model_type": type(model).__name__,
                        "is_trained": hasattr(model, 'feature_importances_') or hasattr(model, 'coef_')
                    }
            
            return analytics
            
        except Exception as e:
            logger.error(f"Error getting learning analytics: {str(e)}")
            return {"error": str(e)}
    
    def clear_learning_data(self, task_type: str = None):
        """Clear learning data for a specific task type or all data"""
        try:
            if task_type:
                self.performance_data = [
                    record for record in self.performance_data
                    if record["task_type"] != task_type
                ]
                self.learning_history = [
                    event for event in self.learning_history
                    if event["task_type"] != task_type
                ]
                logger.info(f"Cleared learning data for {task_type}")
            else:
                self.performance_data.clear()
                self.learning_history.clear()
                logger.info("Cleared all learning data")
                
        except Exception as e:
            logger.error(f"Error clearing learning data: {str(e)}")
    
    def export_learning_data(self, task_type: str = None) -> Dict[str, Any]:
        """Export learning data for analysis"""
        try:
            if task_type:
                data = {
                    "performance_data": [
                        record for record in self.performance_data
                        if record["task_type"] == task_type
                    ],
                    "learning_history": [
                        event for event in self.learning_history
                        if event["task_type"] == task_type
                    ]
                }
            else:
                data = {
                    "performance_data": self.performance_data,
                    "learning_history": self.learning_history,
                    "feature_importance": self.feature_importance
                }
            
            return data
            
        except Exception as e:
            logger.error(f"Error exporting learning data: {str(e)}")
            return {"error": str(e)}
