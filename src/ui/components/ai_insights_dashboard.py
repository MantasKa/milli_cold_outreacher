"""
AI Insights Dashboard Component
Advanced analytics and insights for AI agent performance
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import asyncio

# Import AI components
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from core.ai_orchestrator import AIOrchestrator
from core.performance_learning import PerformanceLearning
from core.adaptive_scoring import AdaptiveScoring

class AIInsightsDashboard:
    """AI Insights Dashboard for advanced analytics"""
    
    def __init__(self):
        self.orchestrator = AIOrchestrator()
        self.performance_learning = PerformanceLearning()
        self.adaptive_scoring = AdaptiveScoring()
    
    def render_dashboard(self):
        """Render the AI insights dashboard"""
        st.set_page_config(
            page_title="AI Insights Dashboard",
            page_icon="📊",
            layout="wide"
        )
        
        st.title("📊 AI Insights Dashboard")
        st.markdown("Advanced analytics and performance insights for AI agents")
        
        # Sidebar for filters
        with st.sidebar:
            st.header("Filters")
            
            # Date range
            date_range = st.date_input(
                "Date Range",
                value=(datetime.now() - timedelta(days=30), datetime.now()),
                max_value=datetime.now()
            )
            
            # Task type filter
            task_types = st.multiselect(
                "Task Types",
                ["icp_generation", "lead_filtering", "engagement_scoring", "intent_scoring"],
                default=["icp_generation", "lead_filtering"]
            )
            
            # Model filter
            models = st.multiselect(
                "Models",
                ["gpt-4", "gpt-3.5-turbo", "claude-3-sonnet", "claude-3-opus"],
                default=["gpt-4", "claude-3-sonnet"]
            )
        
        # Main dashboard content
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "Overview", "Performance", "Learning", "Models", "Costs"
        ])
        
        with tab1:
            self._render_overview_tab(date_range, task_types, models)
        
        with tab2:
            self._render_performance_tab(date_range, task_types, models)
        
        with tab3:
            self._render_learning_tab(date_range, task_types, models)
        
        with tab4:
            self._render_models_tab(date_range, task_types, models)
        
        with tab5:
            self._render_costs_tab(date_range, task_types, models)
    
    def _render_overview_tab(self, date_range, task_types, models):
        """Render overview tab"""
        st.header("📈 Overview")
        
        # Get analytics data
        with st.spinner("Loading overview data..."):
            try:
                analytics = asyncio.run(self.orchestrator.get_performance_metrics())
                
                # Key metrics
                self._render_key_metrics(analytics)
                
                # Performance trends
                self._render_performance_trends(analytics)
                
                # Task distribution
                self._render_task_distribution(analytics)
                
                # Model performance comparison
                self._render_model_comparison(analytics)
                
            except Exception as e:
                st.error(f"Error loading overview data: {str(e)}")
    
    def _render_key_metrics(self, analytics: Dict[str, Any]):
        """Render key metrics cards"""
        st.subheader("Key Metrics")
        
        orchestrator_metrics = analytics.get("orchestrator_metrics", {})
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_requests = orchestrator_metrics.get("total_requests", 0)
            st.metric("Total Requests", f"{total_requests:,}")
        
        with col2:
            successful_requests = orchestrator_metrics.get("successful_requests", 0)
            success_rate = successful_requests / max(total_requests, 1)
            st.metric("Success Rate", f"{success_rate:.1%}")
        
        with col3:
            avg_response_time = orchestrator_metrics.get("average_response_time", 0)
            st.metric("Avg Response Time", f"{avg_response_time:.2f}s")
        
        with col4:
            failed_requests = orchestrator_metrics.get("failed_requests", 0)
            st.metric("Failed Requests", f"{failed_requests:,}")
    
    def _render_performance_trends(self, analytics: Dict[str, Any]):
        """Render performance trends chart"""
        st.subheader("Performance Trends")
        
        # This would typically come from time-series data
        # For now, we'll create mock data
        dates = pd.date_range(start=datetime.now() - timedelta(days=30), end=datetime.now(), freq='D')
        
        # Mock trend data
        np.random.seed(42)
        success_rates = np.random.uniform(0.8, 0.95, len(dates))
        response_times = np.random.uniform(1.5, 3.0, len(dates))
        
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=("Success Rate Over Time", "Response Time Over Time"),
            vertical_spacing=0.1
        )
        
        # Success rate trend
        fig.add_trace(
            go.Scatter(
                x=dates,
                y=success_rates,
                mode='lines+markers',
                name='Success Rate',
                line=dict(color='green')
            ),
            row=1, col=1
        )
        
        # Response time trend
        fig.add_trace(
            go.Scatter(
                x=dates,
                y=response_times,
                mode='lines+markers',
                name='Response Time (s)',
                line=dict(color='blue')
            ),
            row=2, col=1
        )
        
        fig.update_layout(
            height=600,
            showlegend=True,
            title="Performance Trends Over Time"
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def _render_task_distribution(self, analytics: Dict[str, Any]):
        """Render task distribution chart"""
        st.subheader("Task Distribution")
        
        # Mock task distribution data
        task_data = {
            "ICP Generation": 45,
            "Lead Filtering": 30,
            "Engagement Scoring": 15,
            "Intent Scoring": 10
        }
        
        fig = px.pie(
            values=list(task_data.values()),
            names=list(task_data.keys()),
            title="Task Distribution"
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def _render_model_comparison(self, analytics: Dict[str, Any]):
        """Render model performance comparison"""
        st.subheader("Model Performance Comparison")
        
        model_analytics = analytics.get("model_analytics", {})
        
        if "performance_by_model" in model_analytics:
            model_data = []
            for model, perf in model_analytics["performance_by_model"].items():
                model_data.append({
                    "Model": model,
                    "Success Rate": perf.get("success_rate", 0),
                    "Avg Response Time": perf.get("average_response_time", 0),
                    "Total Requests": perf.get("total_requests", 0)
                })
            
            df = pd.DataFrame(model_data)
            
            # Success rate comparison
            fig1 = px.bar(
                df,
                x="Model",
                y="Success Rate",
                title="Success Rate by Model",
                color="Success Rate",
                color_continuous_scale="RdYlGn"
            )
            st.plotly_chart(fig1, use_container_width=True)
            
            # Response time comparison
            fig2 = px.bar(
                df,
                x="Model",
                y="Avg Response Time",
                title="Average Response Time by Model",
                color="Avg Response Time",
                color_continuous_scale="RdYlBu_r"
            )
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("No model performance data available")
    
    def _render_performance_tab(self, date_range, task_types, models):
        """Render performance tab"""
        st.header("⚡ Performance Analysis")
        
        # Performance metrics
        st.subheader("Performance Metrics")
        
        # Get performance insights
        with st.spinner("Loading performance data..."):
            try:
                performance_insights = asyncio.run(self.performance_learning.get_performance_insights())
                
                if "error" in performance_insights:
                    st.error(f"Error loading performance data: {performance_insights['error']}")
                    return
                
                # Display performance metrics
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Total Records", performance_insights.get("total_records", 0))
                
                with col2:
                    st.metric("Average Accuracy", f"{performance_insights.get('average_accuracy', 0):.2f}")
                
                with col3:
                    st.metric("Average Error", f"{performance_insights.get('average_absolute_error', 0):.2f}")
                
                # Performance by task type
                if "performance_by_task" in performance_insights:
                    st.subheader("Performance by Task Type")
                    
                    task_data = []
                    for task, perf in performance_insights["performance_by_task"].items():
                        task_data.append({
                            "Task Type": task,
                            "Total Records": perf.get("total_records", 0),
                            "Average Accuracy": perf.get("average_accuracy", 0),
                            "Average Error": perf.get("average_error", 0)
                        })
                    
                    df = pd.DataFrame(task_data)
                    st.dataframe(df, use_container_width=True)
                    
                    # Accuracy chart
                    fig = px.bar(
                        df,
                        x="Task Type",
                        y="Average Accuracy",
                        title="Accuracy by Task Type",
                        color="Average Accuracy",
                        color_continuous_scale="RdYlGn"
                    )
                    st.plotly_chart(fig, use_container_width=True)
                
            except Exception as e:
                st.error(f"Error loading performance data: {str(e)}")
    
    def _render_learning_tab(self, date_range, task_types, models):
        """Render learning tab"""
        st.header("🧠 Learning Analysis")
        
        # Learning analytics
        st.subheader("Learning Analytics")
        
        with st.spinner("Loading learning data..."):
            try:
                learning_analytics = await self.performance_learning.get_learning_analytics()
                
                if "error" in learning_analytics:
                    st.error(f"Error loading learning data: {learning_analytics['error']}")
                    return
                
                # Display learning metrics
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Total Performance Records", learning_analytics.get("total_performance_records", 0))
                
                with col2:
                    st.metric("Total Learning Events", learning_analytics.get("total_learning_events", 0))
                
                with col3:
                    st.metric("Task Types", len(learning_analytics.get("task_types", [])))
                
                # Learning trends
                if "learning_trends" in learning_analytics:
                    st.subheader("Learning Trends")
                    
                    for task_type, trends in learning_analytics["learning_trends"].items():
                        if trends:
                            st.write(f"**{task_type}**")
                            
                            trend_df = pd.DataFrame(trends)
                            trend_df['timestamp'] = pd.to_datetime(trend_df['timestamp'])
                            
                            fig = make_subplots(
                                rows=1, cols=2,
                                subplot_titles=("R² Score Over Time", "MSE Over Time")
                            )
                            
                            fig.add_trace(
                                go.Scatter(
                                    x=trend_df['timestamp'],
                                    y=trend_df['r2_score'],
                                    mode='lines+markers',
                                    name='R² Score'
                                ),
                                row=1, col=1
                            )
                            
                            fig.add_trace(
                                go.Scatter(
                                    x=trend_df['timestamp'],
                                    y=trend_df['mse'],
                                    mode='lines+markers',
                                    name='MSE'
                                ),
                                row=1, col=2
                            )
                            
                            fig.update_layout(height=400, showlegend=True)
                            st.plotly_chart(fig, use_container_width=True)
                
                # Feature importance
                if "feature_importance" in learning_analytics:
                    st.subheader("Feature Importance")
                    
                    for task_type, importance in learning_analytics["feature_importance"].items():
                        if importance:
                            st.write(f"**{task_type}**")
                            
                            # Create feature importance chart
                            features = [f"Feature {i+1}" for i in range(len(importance))]
                            
                            fig = px.bar(
                                x=features,
                                y=importance,
                                title=f"Feature Importance - {task_type}",
                                labels={"x": "Features", "y": "Importance"}
                            )
                            st.plotly_chart(fig, use_container_width=True)
                
            except Exception as e:
                st.error(f"Error loading learning data: {str(e)}")
    
    def _render_models_tab(self, date_range, task_types, models):
        """Render models tab"""
        st.header("🤖 Model Analysis")
        
        # Model performance
        st.subheader("Model Performance")
        
        with st.spinner("Loading model data..."):
            try:
                model_analytics = await self.orchestrator.model_manager.get_model_analytics()
                
                if "error" in model_analytics:
                    st.error(f"Error loading model data: {model_analytics['error']}")
                    return
                
                # Display model metrics
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Total Requests", model_analytics.get("total_requests", 0))
                
                with col2:
                    st.metric("Success Rate", f"{model_analytics.get('success_rate', 0):.1%}")
                
                with col3:
                    st.metric("Avg Response Time", f"{model_analytics.get('average_response_time', 0):.2f}s")
                
                # Model usage
                if "model_usage" in model_analytics:
                    st.subheader("Model Usage")
                    
                    usage_data = model_analytics["model_usage"]
                    
                    fig = px.pie(
                        values=list(usage_data.values()),
                        names=list(usage_data.keys()),
                        title="Model Usage Distribution"
                    )
                    st.plotly_chart(fig, use_container_width=True)
                
                # Model performance comparison
                if "performance_by_model" in model_analytics:
                    st.subheader("Model Performance Comparison")
                    
                    model_data = []
                    for model, perf in model_analytics["performance_by_model"].items():
                        model_data.append({
                            "Model": model,
                            "Success Rate": perf.get("success_rate", 0),
                            "Avg Response Time": perf.get("average_response_time", 0),
                            "Total Requests": perf.get("total_requests", 0)
                        })
                    
                    df = pd.DataFrame(model_data)
                    
                    # Performance comparison chart
                    fig = make_subplots(
                        rows=1, cols=2,
                        subplot_titles=("Success Rate", "Response Time"),
                        specs=[[{"secondary_y": False}, {"secondary_y": False}]]
                    )
                    
                    fig.add_trace(
                        go.Bar(
                            x=df["Model"],
                            y=df["Success Rate"],
                            name="Success Rate",
                            marker_color="green"
                        ),
                        row=1, col=1
                    )
                    
                    fig.add_trace(
                        go.Bar(
                            x=df["Model"],
                            y=df["Avg Response Time"],
                            name="Response Time (s)",
                            marker_color="blue"
                        ),
                        row=1, col=2
                    )
                    
                    fig.update_layout(height=400, showlegend=True)
                    st.plotly_chart(fig, use_container_width=True)
                
            except Exception as e:
                st.error(f"Error loading model data: {str(e)}")
    
    def _render_costs_tab(self, date_range, task_types, models):
        """Render costs tab"""
        st.header("💰 Cost Analysis")
        
        # Cost tracking
        st.subheader("Cost Tracking")
        
        # Mock cost data
        cost_data = {
            "Model": ["GPT-4", "GPT-3.5-Turbo", "Claude-3-Sonnet", "Claude-3-Opus"],
            "Requests": [150, 300, 200, 50],
            "Cost per 1K Tokens": [0.03, 0.002, 0.015, 0.075],
            "Total Cost": [4.50, 0.60, 3.00, 3.75]
        }
        
        df = pd.DataFrame(cost_data)
        
        # Display cost metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_cost = df["Total Cost"].sum()
            st.metric("Total Cost", f"${total_cost:.2f}")
        
        with col2:
            avg_cost_per_request = total_cost / df["Requests"].sum()
            st.metric("Avg Cost per Request", f"${avg_cost_per_request:.4f}")
        
        with col3:
            most_expensive_model = df.loc[df["Total Cost"].idxmax(), "Model"]
            st.metric("Most Expensive Model", most_expensive_model)
        
        with col4:
            most_used_model = df.loc[df["Requests"].idxmax(), "Model"]
            st.metric("Most Used Model", most_used_model)
        
        # Cost breakdown chart
        fig = px.bar(
            df,
            x="Model",
            y="Total Cost",
            title="Cost Breakdown by Model",
            color="Total Cost",
            color_continuous_scale="Reds"
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Cost vs Usage scatter plot
        fig = px.scatter(
            df,
            x="Requests",
            y="Total Cost",
            size="Cost per 1K Tokens",
            hover_name="Model",
            title="Cost vs Usage by Model",
            labels={"Requests": "Number of Requests", "Total Cost": "Total Cost ($)"}
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Cost trends over time (mock data)
        st.subheader("Cost Trends Over Time")
        
        dates = pd.date_range(start=datetime.now() - timedelta(days=30), end=datetime.now(), freq='D')
        
        # Mock cost trend data
        np.random.seed(42)
        daily_costs = np.random.uniform(0.1, 0.5, len(dates))
        
        fig = px.line(
            x=dates,
            y=daily_costs,
            title="Daily Cost Trends",
            labels={"x": "Date", "y": "Daily Cost ($)"}
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Cost optimization recommendations
        st.subheader("Cost Optimization Recommendations")
        
        recommendations = [
            "Consider using GPT-3.5-Turbo for simpler tasks to reduce costs",
            "Implement caching for frequently requested data",
            "Use Claude-3-Haiku for basic text processing tasks",
            "Monitor token usage and optimize prompts to reduce token consumption",
            "Implement request batching to reduce API call overhead"
        ]
        
        for i, rec in enumerate(recommendations, 1):
            st.write(f"{i}. {rec}")

def main():
    """Main function to run the AI Insights Dashboard"""
    dashboard = AIInsightsDashboard()
    dashboard.render_dashboard()

if __name__ == "__main__":
    main()
