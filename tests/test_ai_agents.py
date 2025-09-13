"""
Unit Tests for AI Agents
"""
import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from core.advanced_icp_agent import AdvancedICPGenerationAgent
from core.lead_filtering_agent import IntelligentLeadFilteringAgent
from core.multi_model_manager import MultiModelManager, ModelType
from core.prompt_engineering import PromptEngineer, PromptStrategy
from core.context_enhancer import ContextEnhancer
from core.adaptive_scoring import AdaptiveScoring
from core.performance_learning import PerformanceLearning
from core.ai_orchestrator import AIOrchestrator

class TestAdvancedICPGenerationAgent:
    """Test cases for AdvancedICPGenerationAgent"""
    
    @pytest.fixture
    def agent(self):
        """Create agent instance for testing"""
        with patch('core.advanced_icp_agent.Anthropic'), \
             patch('core.advanced_icp_agent.OpenAI'), \
             patch('core.advanced_icp_agent.redis.Redis'):
            return AdvancedICPGenerationAgent()
    
    def test_agent_initialization(self, agent):
        """Test agent initialization"""
        assert agent is not None
        assert hasattr(agent, 'anthropic_client')
        assert hasattr(agent, 'openai_client')
        assert hasattr(agent, 'redis_client')
    
    @pytest.mark.asyncio
    async def test_generate_icp_success(self, agent):
        """Test successful ICP generation"""
        # Mock company info
        company_info = {
            "name": "Test Company",
            "industry": "Technology",
            "size": "50-200",
            "location": "San Francisco, CA",
            "description": "A test company",
            "website": "https://testcompany.com"
        }
        
        # Mock OpenAI response
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = '{"target_demographics": {"company_size": "50-200"}}'
        
        with patch.object(agent.openai_client.chat.completions, 'create', return_value=mock_response):
            result = await agent.generate_icp(company_info)
            
            assert result is not None
            assert "metadata" in result
            assert result["metadata"]["ai_generated"] is True
    
    @pytest.mark.asyncio
    async def test_generate_icp_failure(self, agent):
        """Test ICP generation failure"""
        company_info = {"name": "Test Company"}
        
        with patch.object(agent.openai_client.chat.completions, 'create', side_effect=Exception("API Error")):
            with pytest.raises(Exception):
                await agent.generate_icp(company_info)
    
    def test_build_icp_prompt(self, agent):
        """Test ICP prompt building"""
        company_info = {
            "name": "Test Company",
            "industry": "Technology",
            "size": "50-200",
            "location": "San Francisco, CA",
            "description": "A test company",
            "website": "https://testcompany.com"
        }
        
        prompt = agent._build_icp_prompt(company_info)
        
        assert "Test Company" in prompt
        assert "Technology" in prompt
        assert "50-200" in prompt
        assert "San Francisco, CA" in prompt
    
    def test_parse_icp_result(self, agent):
        """Test ICP result parsing"""
        result_text = '{"target_demographics": {"company_size": "50-200"}}'
        
        result = agent._parse_icp_result(result_text, "gpt-4")
        
        assert "target_demographics" in result
        assert result["metadata"]["model_used"] == "gpt-4"
        assert result["metadata"]["ai_generated"] is True

class TestIntelligentLeadFilteringAgent:
    """Test cases for IntelligentLeadFilteringAgent"""
    
    @pytest.fixture
    def agent(self):
        """Create agent instance for testing"""
        with patch('core.lead_filtering_agent.redis.Redis'), \
             patch('core.lead_filtering_agent.SentenceTransformer'), \
             patch('core.lead_filtering_agent.TfidfVectorizer'):
            return IntelligentLeadFilteringAgent()
    
    def test_agent_initialization(self, agent):
        """Test agent initialization"""
        assert agent is not None
        assert hasattr(agent, 'redis_client')
        assert hasattr(agent, 'sentence_model')
        assert hasattr(agent, 'vectorizer')
    
    @pytest.mark.asyncio
    async def test_filter_leads_success(self, agent):
        """Test successful lead filtering"""
        leads = [
            {
                "company_name": "Test Company 1",
                "industry": "Technology",
                "company_size": "50-200",
                "location": "San Francisco, CA"
            },
            {
                "company_name": "Test Company 2",
                "industry": "Healthcare",
                "company_size": "10-50",
                "location": "New York, NY"
            }
        ]
        
        icp_profile = {
            "target_demographics": {
                "company_size": "50-200",
                "industry": "Technology"
            }
        }
        
        result = await agent.filter_leads(leads, icp_profile)
        
        assert isinstance(result, list)
        assert len(result) <= len(leads)
    
    def test_calculate_demographic_score(self, agent):
        """Test demographic score calculation"""
        lead = {
            "company_size": "50-200",
            "industry": "Technology",
            "location": "San Francisco, CA"
        }
        
        icp_profile = {
            "target_demographics": {
                "company_size": "50-200",
                "industry": "Technology",
                "location": "San Francisco, CA"
            }
        }
        
        score = agent._calculate_demographic_score(lead, icp_profile)
        
        assert 0 <= score <= 1
    
    def test_size_matches(self, agent):
        """Test company size matching"""
        assert agent._size_matches("startup", "1-10") is True
        assert agent._size_matches("large", "500+") is True
        assert agent._size_matches("medium", "startup") is False
    
    def test_industry_matches(self, agent):
        """Test industry matching"""
        assert agent._industry_matches("Technology", "Software Technology") is True
        assert agent._industry_matches("Healthcare", "Technology") is False

class TestMultiModelManager:
    """Test cases for MultiModelManager"""
    
    @pytest.fixture
    def manager(self):
        """Create manager instance for testing"""
        with patch('core.multi_model_manager.redis.Redis'):
            return MultiModelManager()
    
    def test_manager_initialization(self, manager):
        """Test manager initialization"""
        assert manager is not None
        assert hasattr(manager, 'model_configs')
        assert hasattr(manager, 'model_status')
        assert hasattr(manager, 'model_performance')
    
    @pytest.mark.asyncio
    async def test_select_best_model(self, manager):
        """Test model selection"""
        model = await manager.select_best_model("icp_generation")
        
        assert model is not None
        assert isinstance(model, ModelType)
    
    @pytest.mark.asyncio
    async def test_validate_model_response(self, manager):
        """Test model response validation"""
        response = '{"test": "data"}'
        
        result = await manager.validate_model_response(ModelType.GPT4, response, "json")
        
        assert result["is_valid"] is True
        assert result["confidence"] > 0
    
    def test_get_available_models(self, manager):
        """Test getting available models"""
        models = manager._get_available_models()
        
        assert isinstance(models, list)
        assert len(models) > 0

class TestPromptEngineer:
    """Test cases for PromptEngineer"""
    
    @pytest.fixture
    def engineer(self):
        """Create engineer instance for testing"""
        return PromptEngineer()
    
    def test_engineer_initialization(self, engineer):
        """Test engineer initialization"""
        assert engineer is not None
        assert hasattr(engineer, 'templates')
        assert hasattr(engineer, 'prompt_history')
    
    def test_generate_prompt(self, engineer):
        """Test prompt generation"""
        prompt = engineer.generate_prompt(
            "icp_generation",
            company_name="Test Company",
            industry="Technology",
            company_size="50-200",
            location="San Francisco, CA",
            description="A test company",
            website="https://testcompany.com"
        )
        
        assert "Test Company" in prompt
        assert "Technology" in prompt
        assert "50-200" in prompt
    
    def test_generate_chain_of_thought_prompt(self, engineer):
        """Test chain of thought prompt generation"""
        task = "Generate an ICP"
        context = {"company": "Test Company"}
        
        prompt = engineer.generate_chain_of_thought_prompt(task, context)
        
        assert "Generate an ICP" in prompt
        assert "Test Company" in prompt
    
    def test_get_prompt_analytics(self, engineer):
        """Test prompt analytics"""
        analytics = engineer.get_prompt_analytics()
        
        assert isinstance(analytics, dict)
        assert "total_prompts" in analytics

class TestContextEnhancer:
    """Test cases for ContextEnhancer"""
    
    @pytest.fixture
    def enhancer(self):
        """Create enhancer instance for testing"""
        with patch('core.context_enhancer.redis.Redis'):
            return ContextEnhancer()
    
    def test_enhancer_initialization(self, enhancer):
        """Test enhancer initialization"""
        assert enhancer is not None
        assert hasattr(enhancer, 'redis_client')
        assert hasattr(enhancer, 'context_cache')
    
    @pytest.mark.asyncio
    async def test_enhance_company_context(self, enhancer):
        """Test company context enhancement"""
        company_info = {
            "name": "Test Company",
            "industry": "Technology"
        }
        
        result = await enhancer.enhance_company_context(company_info)
        
        assert result is not None
        assert "industry_insights" in result
        assert "market_context" in result
    
    def test_get_enhancement_analytics(self, enhancer):
        """Test enhancement analytics"""
        analytics = enhancer.get_enhancement_analytics()
        
        assert isinstance(analytics, dict)

class TestAdaptiveScoring:
    """Test cases for AdaptiveScoring"""
    
    @pytest.fixture
    def scorer(self):
        """Create scorer instance for testing"""
        with patch('core.adaptive_scoring.redis.Redis'):
            return AdaptiveScoring()
    
    def test_scorer_initialization(self, scorer):
        """Test scorer initialization"""
        assert scorer is not None
        assert hasattr(scorer, 'scoring_models')
        assert hasattr(scorer, 'scoring_history')
    
    @pytest.mark.asyncio
    async def test_score_lead_adaptive(self, scorer):
        """Test adaptive lead scoring"""
        lead_info = {
            "company_name": "Test Company",
            "industry": "Technology",
            "company_size": "50-200"
        }
        
        icp_profile = {
            "target_demographics": {
                "company_size": "50-200",
                "industry": "Technology"
            }
        }
        
        result = await scorer.score_lead_adaptive(lead_info, icp_profile)
        
        assert result is not None
        assert "score" in result
        assert "confidence" in result
        assert "reasoning" in result
    
    def test_extract_lead_features(self, scorer):
        """Test lead feature extraction"""
        lead_info = {
            "company_name": "Test Company",
            "industry": "Technology",
            "company_size": "50-200"
        }
        
        icp_profile = {
            "target_demographics": {
                "company_size": "50-200",
                "industry": "Technology"
            }
        }
        
        features = scorer._extract_lead_features(lead_info, icp_profile)
        
        assert isinstance(features, dict)
        assert "company_size_match" in features
        assert "industry_match" in features

class TestPerformanceLearning:
    """Test cases for PerformanceLearning"""
    
    @pytest.fixture
    def learner(self):
        """Create learner instance for testing"""
        with patch('core.performance_learning.redis.Redis'):
            return PerformanceLearning()
    
    def test_learner_initialization(self, learner):
        """Test learner initialization"""
        assert learner is not None
        assert hasattr(learner, 'learning_models')
        assert hasattr(learner, 'performance_data')
    
    @pytest.mark.asyncio
    async def test_record_performance(self, learner):
        """Test performance recording"""
        task_type = "icp_generation"
        input_data = {"company": "Test Company"}
        prediction = {"score": 0.8}
        actual_outcome = {"score": 0.9}
        
        await learner.record_performance(task_type, input_data, prediction, actual_outcome)
        
        assert len(learner.performance_data) == 1
    
    @pytest.mark.asyncio
    async def test_get_performance_insights(self, learner):
        """Test performance insights"""
        insights = await learner.get_performance_insights()
        
        assert isinstance(insights, dict)

class TestAIOrchestrator:
    """Test cases for AIOrchestrator"""
    
    @pytest.fixture
    def orchestrator(self):
        """Create orchestrator instance for testing"""
        with patch('core.ai_orchestrator.redis.Redis'):
            return AIOrchestrator()
    
    def test_orchestrator_initialization(self, orchestrator):
        """Test orchestrator initialization"""
        assert orchestrator is not None
        assert hasattr(orchestrator, 'icp_agent')
        assert hasattr(orchestrator, 'lead_filtering_agent')
        assert hasattr(orchestrator, 'model_manager')
    
    @pytest.mark.asyncio
    async def test_health_check(self, orchestrator):
        """Test health check"""
        health = await orchestrator.health_check()
        
        assert health is not None
        assert "overall_status" in health
        assert "components" in health
    
    @pytest.mark.asyncio
    async def test_get_performance_metrics(self, orchestrator):
        """Test performance metrics"""
        metrics = await orchestrator.get_performance_metrics()
        
        assert isinstance(metrics, dict)

# Integration tests
class TestIntegration:
    """Integration tests"""
    
    @pytest.mark.asyncio
    async def test_end_to_end_icp_generation(self):
        """Test end-to-end ICP generation"""
        # This would test the full workflow
        # For now, just test that components can be imported
        from core.ai_orchestrator import AIOrchestrator
        assert AIOrchestrator is not None
    
    @pytest.mark.asyncio
    async def test_end_to_end_lead_filtering(self):
        """Test end-to-end lead filtering"""
        # This would test the full workflow
        # For now, just test that components can be imported
        from core.lead_filtering_agent import IntelligentLeadFilteringAgent
        assert IntelligentLeadFilteringAgent is not None

if __name__ == "__main__":
    pytest.main([__file__])
