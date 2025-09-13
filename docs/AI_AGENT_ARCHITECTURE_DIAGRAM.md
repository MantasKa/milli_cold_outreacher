# AI Agent Architecture Diagram

## System Overview

```mermaid
graph TB
    subgraph "User Interface Layer"
        UI[Streamlit UI]
        AI_UI[AI Agent Interface]
        DASH[Analytics Dashboard]
    end
    
    subgraph "API Layer"
        MAIN[Main Application]
        API[AI API Endpoints]
        AUTH[Authentication]
    end
    
    subgraph "AI Agent Orchestrator"
        ORCH[AIAgentOrchestrator]
        ICP_AGENT[AdvancedICPGenerationAgent]
        FILTER_AGENT[IntelligentLeadFilteringAgent]
        MULTI_MODEL[MultiModelManager]
    end
    
    subgraph "AI Service Layer"
        OPENAI[OpenAI GPT-4/4o]
        CLAUDE[Anthropic Claude-3]
        EMBEDDINGS[Vector Embeddings]
        KNOWLEDGE[Industry Knowledge Base]
    end
    
    subgraph "Learning & Adaptation"
        LEARNING[PerformanceBasedLearning]
        ADAPTATION[RealTimeAdaptation]
        FEEDBACK[FeedbackCollector]
    end
    
    subgraph "Data Layer"
        DB[(SQLite/PostgreSQL)]
        VECTOR_DB[(Vector Database)]
        CACHE[(Redis Cache)]
        LOGS[(Logs & Metrics)]
    end
    
    UI --> MAIN
    AI_UI --> API
    DASH --> API
    MAIN --> ORCH
    API --> ORCH
    ORCH --> ICP_AGENT
    ORCH --> FILTER_AGENT
    ORCH --> MULTI_MODEL
    ICP_AGENT --> OPENAI
    ICP_AGENT --> CLAUDE
    FILTER_AGENT --> OPENAI
    FILTER_AGENT --> CLAUDE
    MULTI_MODEL --> EMBEDDINGS
    MULTI_MODEL --> KNOWLEDGE
    LEARNING --> DB
    ADAPTATION --> LEARNING
    FEEDBACK --> LEARNING
    ORCH --> DB
    ORCH --> VECTOR_DB
    ORCH --> CACHE
    ORCH --> LOGS
```

## Implementation Phases

```mermaid
gantt
    title AI Agent Implementation Timeline
    dateFormat  YYYY-MM-DD
    section Phase 1: Foundation
    Core AI Agent Classes    :p1-1, 2024-01-01, 7d
    Data Models & Schemas    :p1-2, after p1-1, 3d
    Configuration Updates    :p1-3, after p1-1, 2d
    Unit Tests Phase 1       :p1-4, after p1-2, 2d
    
    section Phase 2: Intelligence
    Advanced Prompt Engineering :p2-1, after p1-4, 5d
    Context Enhancement        :p2-2, after p2-1, 3d
    Adaptive Scoring System    :p2-3, after p2-1, 4d
    Integration Tests Phase 2  :p2-4, after p2-3, 2d
    
    section Phase 3: Learning
    Performance Learning System :p3-1, after p2-4, 5d
    Real-time Adaptation       :p3-2, after p3-1, 3d
    Feedback Loops             :p3-3, after p3-1, 4d
    Learning Tests             :p3-4, after p3-3, 2d
    
    section Phase 4: Integration
    Enhanced AI Service        :p4-1, after p3-4, 3d
    New UI Components          :p4-2, after p4-1, 4d
    API Endpoints              :p4-3, after p4-1, 3d
    Final Integration Tests    :p4-4, after p4-2, 3d
```

## Data Flow Diagram

```mermaid
sequenceDiagram
    participant U as User
    participant UI as Streamlit UI
    participant API as AI API
    participant ORCH as AI Orchestrator
    participant ICP as ICP Agent
    participant FILTER as Filter Agent
    participant AI as AI Models
    participant DB as Database
    
    U->>UI: Request ICP Generation
    UI->>API: POST /api/ai/generate-icp
    API->>ORCH: Orchestrate ICP Generation
    ORCH->>ICP: Generate Comprehensive ICP
    ICP->>AI: Call OpenAI/Claude
    AI-->>ICP: Return AI Response
    ICP->>ICP: Process & Validate
    ICP-->>ORCH: Return ICP Profile
    ORCH->>DB: Store ICP Profile
    ORCH-->>API: Return Response
    API-->>UI: Return ICP Data
    UI-->>U: Display Generated ICP
    
    U->>UI: Request Lead Filtering
    UI->>API: POST /api/ai/generate-filtering-prompt
    API->>ORCH: Orchestrate Filtering
    ORCH->>FILTER: Generate Filtering Prompt
    FILTER->>AI: Call AI Models
    AI-->>FILTER: Return Prompt
    FILTER-->>ORCH: Return Filtering Prompt
    ORCH-->>API: Return Response
    API-->>UI: Return Filtering Prompt
    UI-->>U: Display Filtering Prompt
```

## Component Dependencies

```mermaid
graph LR
    subgraph "Core Dependencies"
        A[AdvancedICPGenerationAgent] --> B[MultiModelManager]
        C[IntelligentLeadFilteringAgent] --> B
        B --> D[OpenAI Client]
        B --> E[Claude Client]
        B --> F[Vector Database]
    end
    
    subgraph "Learning Dependencies"
        G[PerformanceBasedLearning] --> H[Database]
        I[RealTimeAdaptation] --> G
        J[FeedbackCollector] --> G
    end
    
    subgraph "UI Dependencies"
        K[AIAgentInterface] --> L[AI API Endpoints]
        M[Analytics Dashboard] --> L
        L --> N[AIAgentOrchestrator]
    end
    
    A --> G
    C --> G
    N --> A
    N --> C
    N --> G
```

