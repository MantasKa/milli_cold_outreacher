-- Lead Discovery Tables Migration
-- Add tables for lead discovery functionality

-- Lead Discovery Sessions Table
CREATE TABLE IF NOT EXISTS lead_discovery_sessions (
    id INTEGER PRIMARY KEY,
    icp_profile_id INTEGER,
    search_parameters JSON,
    prompts_generated JSON,
    leads_found INTEGER DEFAULT 0,
    leads_validated INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (icp_profile_id) REFERENCES icp_profiles(id)
);

-- Discovered Leads Table
CREATE TABLE IF NOT EXISTS discovered_leads (
    id INTEGER PRIMARY KEY,
    session_id INTEGER,
    source VARCHAR(100),
    raw_data JSON,
    processed_data JSON,
    validation_score FLOAT,
    is_validated BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id) REFERENCES lead_discovery_sessions(id)
);

-- Data Sources Table
CREATE TABLE IF NOT EXISTS data_sources (
    id INTEGER PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    type VARCHAR(50) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    last_used TIMESTAMP,
    configuration JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Lead Discovery Metrics Table
CREATE TABLE IF NOT EXISTS lead_discovery_metrics (
    id INTEGER PRIMARY KEY,
    session_id INTEGER,
    metric_name VARCHAR(100),
    metric_value FLOAT,
    metric_data JSON,
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id) REFERENCES lead_discovery_sessions(id)
);

-- Search Strategies Table
CREATE TABLE IF NOT EXISTS search_strategies (
    id INTEGER PRIMARY KEY,
    session_id INTEGER,
    strategy_name VARCHAR(100),
    strategy_type VARCHAR(50),
    parameters JSON,
    results_count INTEGER DEFAULT 0,
    success_rate FLOAT DEFAULT 0.0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id) REFERENCES lead_discovery_sessions(id)
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_lead_discovery_sessions_icp_profile ON lead_discovery_sessions(icp_profile_id);
CREATE INDEX IF NOT EXISTS idx_lead_discovery_sessions_created_at ON lead_discovery_sessions(created_at);
CREATE INDEX IF NOT EXISTS idx_discovered_leads_session_id ON discovered_leads(session_id);
CREATE INDEX IF NOT EXISTS idx_discovered_leads_source ON discovered_leads(source);
CREATE INDEX IF NOT EXISTS idx_discovered_leads_validation_score ON discovered_leads(validation_score);
CREATE INDEX IF NOT EXISTS idx_data_sources_type ON data_sources(type);
CREATE INDEX IF NOT EXISTS idx_data_sources_is_active ON data_sources(is_active);
CREATE INDEX IF NOT EXISTS idx_lead_discovery_metrics_session_id ON lead_discovery_metrics(session_id);
CREATE INDEX IF NOT EXISTS idx_search_strategies_session_id ON search_strategies(session_id);
