"""
Adaptive Scoring Module
Provides intelligent scoring that adapts based on performance and feedback
"""
import json
import logging
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
import redis
from config import settings

logger = logging.getLogger(__name__)

class AdaptiveScoring:
    """
    Adaptive scoring system that learns and improves over time
    """
    
    def __init__(self):
        self.redis_client = redis.Redis.from_url(settings.REDIS_URL)
        self.scoring_models = {}
        self.scoring_history = []
        self.performance_metrics = {}
        self.feature_importance = {}
        
        # Initialize scoring models
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize scoring models"""
        self.scoring_models = {
            "lead_scoring": RandomForestRegressor(n_estimators=100, random_state=42),
            "icp_quality": RandomForestRegressor(n_estimators=100, random_state=42),
            "engagement_scoring": LinearRegression(),
            "intent_scoring": RandomForestRegressor(n_estimators=100, random_state=42)
        }
        
        self.scalers = {
            "lead_scoring": StandardScaler(),
            "icp_quality": StandardScaler(),
            "engagement_scoring": StandardScaler(),
            "intent_scoring": StandardScaler()
        }
    
    async def score_lead_adaptive(self, lead_info: Dict[str, Any], icp_profile: Dict[str, Any]) -> Dict[str, Any]:
        """
        Score a lead using adaptive scoring
        
        Args:
            lead_info: Lead information
            icp_profile: ICP profile to match against
            
        Returns:
            Scoring result with confidence and reasoning
        """
        try:
            # Extract features
            features = self._extract_lead_features(lead_info, icp_profile)
            
            # Get base score
            base_score = self._calculate_base_score(features)
            
            # Apply adaptive adjustments
            adaptive_score = await self._apply_adaptive_adjustments(
                "lead_scoring", features, base_score
            )
            
            # Calculate confidence
            confidence = self._calculate_confidence(features, adaptive_score)
            
            # Generate reasoning
            reasoning = self._generate_scoring_reasoning(features, adaptive_score)
            
            result = {
                "score": adaptive_score,
                "confidence": confidence,
                "reasoning": reasoning,
                "features_used": list(features.keys()),
                "base_score": base_score,
                "adaptive_adjustments": adaptive_score - base_score,
                "timestamp": datetime.now().isoformat()
            }
            
            # Store scoring result
            self._store_scoring_result("lead_scoring", features, adaptive_score, result)
            
            return result
            
        except Exception as e:
            logger.error(f"Error in adaptive lead scoring: {str(e)}")
            return {
                "score": 0.5,
                "confidence": 0.0,
                "reasoning": "Scoring failed",
                "error": str(e)
            }
    
    async def score_icp_quality(self, icp_profile: Dict[str, Any]) -> Dict[str, Any]:
        """
        Score ICP quality using adaptive scoring
        
        Args:
            icp_profile: ICP profile to score
            
        Returns:
            Quality scoring result
        """
        try:
            # Extract features
            features = self._extract_icp_features(icp_profile)
            
            # Get base quality score
            base_score = self._calculate_icp_base_score(features)
            
            # Apply adaptive adjustments
            adaptive_score = await self._apply_adaptive_adjustments(
                "icp_quality", features, base_score
            )
            
            # Calculate confidence
            confidence = self._calculate_confidence(features, adaptive_score)
            
            # Generate reasoning
            reasoning = self._generate_icp_reasoning(features, adaptive_score)
            
            result = {
                "quality_score": adaptive_score,
                "confidence": confidence,
                "reasoning": reasoning,
                "features_used": list(features.keys()),
                "base_score": base_score,
                "adaptive_adjustments": adaptive_score - base_score,
                "timestamp": datetime.now().isoformat()
            }
            
            # Store scoring result
            self._store_scoring_result("icp_quality", features, adaptive_score, result)
            
            return result
            
        except Exception as e:
            logger.error(f"Error in adaptive ICP scoring: {str(e)}")
            return {
                "quality_score": 0.5,
                "confidence": 0.0,
                "reasoning": "Scoring failed",
                "error": str(e)
            }
    
    def _extract_lead_features(self, lead_info: Dict[str, Any], icp_profile: Dict[str, Any]) -> Dict[str, float]:
        """Extract features for lead scoring"""
        features = {}
        
        # Demographic features
        features["company_size_match"] = self._calculate_size_match(
            lead_info.get("company_size", ""),
            icp_profile.get("target_demographics", {}).get("company_size", "")
        )
        
        features["industry_match"] = self._calculate_industry_match(
            lead_info.get("industry", ""),
            icp_profile.get("target_demographics", {}).get("industry", "")
        )
        
        features["location_match"] = self._calculate_location_match(
            lead_info.get("location", ""),
            icp_profile.get("target_demographics", {}).get("location", "")
        )
        
        # Behavioral features
        features["engagement_level"] = self._calculate_engagement_level(lead_info)
        features["research_activity"] = self._calculate_research_activity(lead_info)
        features["communication_frequency"] = self._calculate_communication_frequency(lead_info)
        
        # Pain point features
        features["pain_point_alignment"] = self._calculate_pain_point_alignment(
            lead_info, icp_profile
        )
        
        # Intent features
        features["intent_signals"] = self._calculate_intent_signals(lead_info)
        features["urgency_indicators"] = self._calculate_urgency_indicators(lead_info)
        
        # Quality features
        features["data_completeness"] = self._calculate_data_completeness(lead_info)
        features["data_quality"] = self._calculate_data_quality(lead_info)
        
        return features
    
    def _extract_icp_features(self, icp_profile: Dict[str, Any]) -> Dict[str, float]:
        """Extract features for ICP quality scoring"""
        features = {}
        
        # Completeness features
        features["demographic_completeness"] = self._calculate_demographic_completeness(icp_profile)
        features["psychographic_completeness"] = self._calculate_psychographic_completeness(icp_profile)
        features["behavioral_completeness"] = self._calculate_behavioral_completeness(icp_profile)
        
        # Quality features
        features["pain_point_specificity"] = self._calculate_pain_point_specificity(icp_profile)
        features["success_metric_clarity"] = self._calculate_success_metric_clarity(icp_profile)
        features["decision_maker_detail"] = self._calculate_decision_maker_detail(icp_profile)
        
        # Consistency features
        features["internal_consistency"] = self._calculate_internal_consistency(icp_profile)
        features["logical_coherence"] = self._calculate_logical_coherence(icp_profile)
        
        # Actionability features
        features["actionability"] = self._calculate_actionability(icp_profile)
        features["specificity"] = self._calculate_specificity(icp_profile)
        
        return features
    
    def _calculate_base_score(self, features: Dict[str, float]) -> float:
        """Calculate base score from features"""
        # Simple weighted average
        weights = {
            "company_size_match": 0.2,
            "industry_match": 0.2,
            "location_match": 0.1,
            "engagement_level": 0.15,
            "research_activity": 0.1,
            "pain_point_alignment": 0.15,
            "intent_signals": 0.1
        }
        
        score = 0.0
        total_weight = 0.0
        
        for feature, weight in weights.items():
            if feature in features:
                score += features[feature] * weight
                total_weight += weight
        
        return score / total_weight if total_weight > 0 else 0.5
    
    def _calculate_icp_base_score(self, features: Dict[str, float]) -> float:
        """Calculate base ICP quality score"""
        weights = {
            "demographic_completeness": 0.2,
            "psychographic_completeness": 0.2,
            "behavioral_completeness": 0.2,
            "pain_point_specificity": 0.15,
            "success_metric_clarity": 0.15,
            "actionability": 0.1
        }
        
        score = 0.0
        total_weight = 0.0
        
        for feature, weight in weights.items():
            if feature in features:
                score += features[feature] * weight
                total_weight += weight
        
        return score / total_weight if total_weight > 0 else 0.5
    
    async def _apply_adaptive_adjustments(self, model_name: str, features: Dict[str, float], base_score: float) -> float:
        """Apply adaptive adjustments to the base score"""
        try:
            # Get historical performance
            historical_data = self._get_historical_data(model_name)
            
            if not historical_data:
                return base_score
            
            # Train model if we have enough data
            if len(historical_data) > 10:
                model = self.scoring_models[model_name]
                scaler = self.scalers[model_name]
                
                # Prepare training data
                X = np.array([list(entry["features"].values()) for entry in historical_data])
                y = np.array([entry["actual_score"] for entry in historical_data])
                
                # Scale features
                X_scaled = scaler.fit_transform(X)
                
                # Train model
                model.fit(X_scaled, y)
                
                # Make prediction
                feature_array = np.array([list(features.values())])
                feature_array_scaled = scaler.transform(feature_array)
                predicted_score = model.predict(feature_array_scaled)[0]
                
                # Blend with base score
                alpha = 0.7  # Weight for model prediction
                adjusted_score = alpha * predicted_score + (1 - alpha) * base_score
                
                return max(0.0, min(1.0, adjusted_score))
            
            return base_score
            
        except Exception as e:
            logger.error(f"Error applying adaptive adjustments: {str(e)}")
            return base_score
    
    def _calculate_confidence(self, features: Dict[str, float], score: float) -> float:
        """Calculate confidence in the score"""
        # Base confidence on feature completeness and score consistency
        feature_completeness = len([f for f in features.values() if f is not None]) / len(features)
        score_consistency = 1.0 - abs(score - 0.5) * 2  # Higher confidence for extreme scores
        
        confidence = (feature_completeness + score_consistency) / 2
        return max(0.0, min(1.0, confidence))
    
    def _generate_scoring_reasoning(self, features: Dict[str, float], score: float) -> str:
        """Generate reasoning for the scoring result"""
        reasoning_parts = []
        
        # High scoring factors
        high_factors = [k for k, v in features.items() if v > 0.7]
        if high_factors:
            reasoning_parts.append(f"Strong indicators: {', '.join(high_factors)}")
        
        # Low scoring factors
        low_factors = [k for k, v in features.items() if v < 0.3]
        if low_factors:
            reasoning_parts.append(f"Areas of concern: {', '.join(low_factors)}")
        
        # Overall assessment
        if score > 0.8:
            reasoning_parts.append("Excellent match with high conversion potential")
        elif score > 0.6:
            reasoning_parts.append("Good match with solid conversion potential")
        elif score > 0.4:
            reasoning_parts.append("Moderate match with some conversion potential")
        else:
            reasoning_parts.append("Weak match with low conversion potential")
        
        return ". ".join(reasoning_parts)
    
    def _generate_icp_reasoning(self, features: Dict[str, float], score: float) -> str:
        """Generate reasoning for ICP quality scoring"""
        reasoning_parts = []
        
        # Completeness assessment
        completeness_score = np.mean([
            features.get("demographic_completeness", 0),
            features.get("psychographic_completeness", 0),
            features.get("behavioral_completeness", 0)
        ])
        
        if completeness_score > 0.8:
            reasoning_parts.append("Comprehensive profile with all key areas covered")
        elif completeness_score > 0.6:
            reasoning_parts.append("Good coverage with minor gaps")
        else:
            reasoning_parts.append("Incomplete profile with significant gaps")
        
        # Quality assessment
        quality_score = np.mean([
            features.get("pain_point_specificity", 0),
            features.get("success_metric_clarity", 0),
            features.get("actionability", 0)
        ])
        
        if quality_score > 0.8:
            reasoning_parts.append("High-quality, actionable insights")
        elif quality_score > 0.6:
            reasoning_parts.append("Good quality with room for improvement")
        else:
            reasoning_parts.append("Needs significant improvement in quality")
        
        return ". ".join(reasoning_parts)
    
    def _store_scoring_result(self, model_name: str, features: Dict[str, float], score: float, result: Dict[str, Any]):
        """Store scoring result for learning"""
        self.scoring_history.append({
            "model": model_name,
            "features": features,
            "predicted_score": score,
            "timestamp": datetime.now().isoformat(),
            "result": result
        })
        
        # Keep only recent history
        if len(self.scoring_history) > 1000:
            self.scoring_history = self.scoring_history[-1000:]
    
    def _get_historical_data(self, model_name: str) -> List[Dict[str, Any]]:
        """Get historical data for model training"""
        # Filter by model and recent data
        cutoff_date = datetime.now() - timedelta(days=30)
        
        historical_data = [
            entry for entry in self.scoring_history
            if entry["model"] == model_name and
            datetime.fromisoformat(entry["timestamp"]) > cutoff_date
        ]
        
        return historical_data
    
    def update_performance_feedback(self, scoring_id: str, actual_score: float, feedback: Dict[str, Any]):
        """Update scoring with actual performance feedback"""
        try:
            # Find the scoring entry
            for entry in self.scoring_history:
                if entry.get("result", {}).get("timestamp") == scoring_id:
                    entry["actual_score"] = actual_score
                    entry["feedback"] = feedback
                    entry["feedback_timestamp"] = datetime.now().isoformat()
                    break
            
            logger.info(f"Updated performance feedback for scoring {scoring_id}")
            
        except Exception as e:
            logger.error(f"Error updating performance feedback: {str(e)}")
    
    def get_scoring_analytics(self) -> Dict[str, Any]:
        """Get analytics about scoring performance"""
        if not self.scoring_history:
            return {"message": "No scoring data available"}
        
        # Calculate accuracy metrics
        entries_with_feedback = [
            entry for entry in self.scoring_history
            if "actual_score" in entry
        ]
        
        if not entries_with_feedback:
            return {"message": "No feedback data available"}
        
        # Calculate accuracy
        predicted_scores = [entry["predicted_score"] for entry in entries_with_feedback]
        actual_scores = [entry["actual_score"] for entry in entries_with_feedback]
        
        mae = np.mean(np.abs(np.array(predicted_scores) - np.array(actual_scores)))
        mse = np.mean((np.array(predicted_scores) - np.array(actual_scores)) ** 2)
        rmse = np.sqrt(mse)
        
        # Calculate correlation
        correlation = np.corrcoef(predicted_scores, actual_scores)[0, 1]
        
        return {
            "total_scorings": len(self.scoring_history),
            "scorings_with_feedback": len(entries_with_feedback),
            "mean_absolute_error": mae,
            "root_mean_square_error": rmse,
            "correlation": correlation,
            "accuracy_trend": self._calculate_accuracy_trend(entries_with_feedback)
        }
    
    def _calculate_accuracy_trend(self, entries_with_feedback: List[Dict[str, Any]]) -> str:
        """Calculate accuracy trend over time"""
        if len(entries_with_feedback) < 10:
            return "Insufficient data"
        
        # Sort by timestamp
        sorted_entries = sorted(entries_with_feedback, key=lambda x: x["timestamp"])
        
        # Calculate accuracy for first and last half
        mid_point = len(sorted_entries) // 2
        first_half = sorted_entries[:mid_point]
        last_half = sorted_entries[mid_point:]
        
        first_half_mae = np.mean([
            abs(entry["predicted_score"] - entry["actual_score"])
            for entry in first_half
        ])
        
        last_half_mae = np.mean([
            abs(entry["predicted_score"] - entry["actual_score"])
            for entry in last_half
        ])
        
        if last_half_mae < first_half_mae * 0.9:
            return "Improving"
        elif last_half_mae > first_half_mae * 1.1:
            return "Declining"
        else:
            return "Stable"
    
    # Helper methods for feature calculation
    def _calculate_size_match(self, lead_size: str, target_size: str) -> float:
        """Calculate company size match score"""
        if not lead_size or not target_size:
            return 0.5
        
        size_mapping = {
            "startup": ["startup", "small", "1-10", "1-50"],
            "small": ["small", "startup", "1-50", "1-100"],
            "medium": ["medium", "mid", "50-500", "100-1000"],
            "large": ["large", "enterprise", "500+", "1000+"]
        }
        
        target_sizes = size_mapping.get(target_size.lower(), [target_size.lower()])
        lead_size_lower = lead_size.lower()
        
        return 1.0 if any(size in lead_size_lower for size in target_sizes) else 0.0
    
    def _calculate_industry_match(self, lead_industry: str, target_industry: str) -> float:
        """Calculate industry match score"""
        if not lead_industry or not target_industry:
            return 0.5
        
        return 1.0 if target_industry.lower() in lead_industry.lower() else 0.0
    
    def _calculate_location_match(self, lead_location: str, target_location: str) -> float:
        """Calculate location match score"""
        if not lead_location or not target_location:
            return 0.5
        
        return 1.0 if target_location.lower() in lead_location.lower() else 0.0
    
    def _calculate_engagement_level(self, lead_info: Dict[str, Any]) -> float:
        """Calculate engagement level score"""
        engagement_indicators = [
            "website_visits", "email_opens", "content_downloads",
            "social_media_engagement", "event_attendance"
        ]
        
        score = 0.0
        for indicator in engagement_indicators:
            if indicator in lead_info and lead_info[indicator]:
                score += 0.2
        
        return min(1.0, score)
    
    def _calculate_research_activity(self, lead_info: Dict[str, Any]) -> float:
        """Calculate research activity score"""
        research_indicators = [
            "pricing_page_visits", "demo_requests", "competitor_research",
            "case_study_downloads", "whitepaper_downloads"
        ]
        
        score = 0.0
        for indicator in research_indicators:
            if indicator in lead_info and lead_info[indicator]:
                score += 0.25
        
        return min(1.0, score)
    
    def _calculate_communication_frequency(self, lead_info: Dict[str, Any]) -> float:
        """Calculate communication frequency score"""
        # This would typically be calculated from actual communication data
        return 0.5  # Placeholder
    
    def _calculate_pain_point_alignment(self, lead_info: Dict[str, Any], icp_profile: Dict[str, Any]) -> float:
        """Calculate pain point alignment score"""
        if "pain_points" not in icp_profile:
            return 0.5
        
        icp_pain_points = icp_profile["pain_points"]
        if isinstance(icp_pain_points, str):
            icp_pain_points = [icp_pain_points]
        
        lead_text = ' '.join([
            str(lead_info.get("description", "")),
            str(lead_info.get("challenges", "")),
            str(lead_info.get("needs", ""))
        ]).lower()
        
        if not lead_text:
            return 0.5
        
        # Simple keyword matching
        matches = sum(1 for pain_point in icp_pain_points if pain_point.lower() in lead_text)
        return matches / len(icp_pain_points) if icp_pain_points else 0.5
    
    def _calculate_intent_signals(self, lead_info: Dict[str, Any]) -> float:
        """Calculate intent signals score"""
        intent_indicators = [
            "pricing_page_visits", "demo_requests", "competitor_research",
            "budget_questions", "timeline_questions"
        ]
        
        score = 0.0
        for indicator in intent_indicators:
            if indicator in lead_info and lead_info[indicator]:
                score += 0.2
        
        return min(1.0, score)
    
    def _calculate_urgency_indicators(self, lead_info: Dict[str, Any]) -> float:
        """Calculate urgency indicators score"""
        urgency_indicators = [
            "immediate_need", "deadline_pressure", "competitive_threat",
            "regulatory_deadline", "growth_target"
        ]
        
        score = 0.0
        for indicator in urgency_indicators:
            if indicator in lead_info and lead_info[indicator]:
                score += 0.2
        
        return min(1.0, score)
    
    def _calculate_data_completeness(self, lead_info: Dict[str, Any]) -> float:
        """Calculate data completeness score"""
        required_fields = ["company_name", "industry", "company_size", "location"]
        present_fields = sum(1 for field in required_fields if field in lead_info and lead_info[field])
        return present_fields / len(required_fields)
    
    def _calculate_data_quality(self, lead_info: Dict[str, Any]) -> float:
        """Calculate data quality score"""
        # Simple quality check based on field length and content
        quality_score = 0.0
        total_fields = 0
        
        for field, value in lead_info.items():
            if isinstance(value, str) and value.strip():
                total_fields += 1
                if len(value.strip()) > 10:  # Minimum length for quality
                    quality_score += 1
        
        return quality_score / total_fields if total_fields > 0 else 0.5
    
    # ICP quality calculation methods
    def _calculate_demographic_completeness(self, icp_profile: Dict[str, Any]) -> float:
        """Calculate demographic completeness score"""
        if "target_demographics" not in icp_profile:
            return 0.0
        
        demographics = icp_profile["target_demographics"]
        required_fields = ["company_size", "industry", "location"]
        present_fields = sum(1 for field in required_fields if field in demographics and demographics[field])
        return present_fields / len(required_fields)
    
    def _calculate_psychographic_completeness(self, icp_profile: Dict[str, Any]) -> float:
        """Calculate psychographic completeness score"""
        if "psychographics" not in icp_profile:
            return 0.0
        
        psychographics = icp_profile["psychographics"]
        required_fields = ["company_culture", "values", "decision_making_style"]
        present_fields = sum(1 for field in required_fields if field in psychographics and psychographics[field])
        return present_fields / len(required_fields)
    
    def _calculate_behavioral_completeness(self, icp_profile: Dict[str, Any]) -> float:
        """Calculate behavioral completeness score"""
        if "behavioral_patterns" not in icp_profile:
            return 0.0
        
        behavioral = icp_profile["behavioral_patterns"]
        required_fields = ["buying_behavior", "research_process", "evaluation_criteria"]
        present_fields = sum(1 for field in required_fields if field in behavioral and behavioral[field])
        return present_fields / len(required_fields)
    
    def _calculate_pain_point_specificity(self, icp_profile: Dict[str, Any]) -> float:
        """Calculate pain point specificity score"""
        if "pain_points" not in icp_profile:
            return 0.0
        
        pain_points = icp_profile["pain_points"]
        if isinstance(pain_points, str):
            pain_points = [pain_points]
        
        if not pain_points:
            return 0.0
        
        # Check for specificity (length and detail)
        specificity_score = 0.0
        for pain_point in pain_points:
            if len(pain_point) > 20:  # Minimum length for specificity
                specificity_score += 1
        
        return specificity_score / len(pain_points)
    
    def _calculate_success_metric_clarity(self, icp_profile: Dict[str, Any]) -> float:
        """Calculate success metric clarity score"""
        if "success_metrics" not in icp_profile:
            return 0.0
        
        success_metrics = icp_profile["success_metrics"]
        required_fields = ["primary_goals", "kpis", "roi_expectations"]
        present_fields = sum(1 for field in required_fields if field in success_metrics and success_metrics[field])
        return present_fields / len(required_fields)
    
    def _calculate_decision_maker_detail(self, icp_profile: Dict[str, Any]) -> float:
        """Calculate decision maker detail score"""
        if "decision_makers" not in icp_profile:
            return 0.0
        
        decision_makers = icp_profile["decision_makers"]
        required_fields = ["primary_roles", "influence_hierarchy", "stakeholder_priorities"]
        present_fields = sum(1 for field in required_fields if field in decision_makers and decision_makers[field])
        return present_fields / len(required_fields)
    
    def _calculate_internal_consistency(self, icp_profile: Dict[str, Any]) -> float:
        """Calculate internal consistency score"""
        # Simple consistency check
        consistency_score = 1.0
        
        # Check for contradictions between sections
        if "target_demographics" in icp_profile and "psychographics" in icp_profile:
            demographics = icp_profile["target_demographics"]
            psychographics = icp_profile["psychographics"]
            
            # Check if company size aligns with culture
            if "company_size" in demographics and "company_culture" in psychographics:
                size = demographics["company_size"]
                culture = psychographics["company_culture"]
                
                # Simple consistency check
                if "startup" in size.lower() and "corporate" in culture.lower():
                    consistency_score -= 0.2
        
        return max(0.0, consistency_score)
    
    def _calculate_logical_coherence(self, icp_profile: Dict[str, Any]) -> float:
        """Calculate logical coherence score"""
        # Simple coherence check
        coherence_score = 1.0
        
        # Check if pain points align with success metrics
        if "pain_points" in icp_profile and "success_metrics" in icp_profile:
            pain_points = icp_profile["pain_points"]
            success_metrics = icp_profile["success_metrics"]
            
            if isinstance(pain_points, str):
                pain_points = [pain_points]
            
            # Simple alignment check
            if pain_points and "primary_goals" in success_metrics:
                # This would typically involve more sophisticated NLP
                coherence_score = 0.8  # Placeholder
        
        return coherence_score
    
    def _calculate_actionability(self, icp_profile: Dict[str, Any]) -> float:
        """Calculate actionability score"""
        actionability_score = 0.0
        
        # Check for actionable elements
        if "pain_points" in icp_profile:
            actionability_score += 0.3
        
        if "success_metrics" in icp_profile:
            actionability_score += 0.3
        
        if "decision_makers" in icp_profile:
            actionability_score += 0.2
        
        if "budget_range" in icp_profile:
            actionability_score += 0.2
        
        return min(1.0, actionability_score)
    
    def _calculate_specificity(self, icp_profile: Dict[str, Any]) -> float:
        """Calculate specificity score"""
        specificity_score = 0.0
        
        # Check for specific details in each section
        sections = ["target_demographics", "psychographics", "behavioral_patterns", "pain_points"]
        
        for section in sections:
            if section in icp_profile:
                content = icp_profile[section]
                if isinstance(content, dict):
                    # Check if values are specific (not generic)
                    specific_values = sum(1 for v in content.values() if isinstance(v, str) and len(v) > 10)
                    specificity_score += specific_values / len(content) if content else 0
                elif isinstance(content, list):
                    # Check if list items are specific
                    specific_items = sum(1 for item in content if isinstance(item, str) and len(item) > 10)
                    specificity_score += specific_items / len(content) if content else 0
        
        return specificity_score / len(sections)
