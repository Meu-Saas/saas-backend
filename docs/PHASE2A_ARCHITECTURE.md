# KAM OS - Phase 2A Architecture Documentation

## Overview

This document describes the architectural changes made during Phase 2A of the KAM OS refactoring. The goal was to create a solid, modular, scalable SaaS foundation that can evolve into a full KAM CRM with AI as a core product component.

## Architecture Before Phase 2A

The backend had a flat structure with all code in the `app/` directory:

```
app/
  routers/           # API endpoints mixed with business logic
  models/            # SQLAlchemy models
  schemas/           # Pydantic schemas
  services/          # Mixed services (AI calls directly in routers)
  core/              # Configuration and utilities
  main.py
```

**Problems:**
- No clear domain separation
- AI logic scattered across routers
- Business logic mixed with framework code
- No reusable AI pipelines
- Difficult to test and maintain

## Architecture After Phase 2A

The backend now follows Clean Architecture + DDD-lite principles:

```
app/
  domain/                    # Business domain (framework-agnostic)
    kam/                     # KAM domain (heart of the product)
      entities/
        account_strategy.py
        stakeholder_map.py
        growth_plan.py
        relationship_risk.py
        account_objective.py
      __init__.py
    __init__.py
  
  infrastructure/            # External services and adapters
    ai/                      # AI layer (motor of KAM flow)
      adapters/
        base_adapter.py      # Abstract base for AI providers
        openai_adapter.py    # OpenAI implementation
      prompts/
        meeting_analysis.py
        pain_points.py
        next_steps.py
        followup_email.py
        account_health.py
        growth_opportunity.py
      pipelines/
        base_pipeline.py
        meeting_summary.py
        pain_points_extraction.py
        next_steps_generation.py
        followup_email_generation.py
        account_health_analysis.py
        growth_opportunity_detection.py
        kam_meeting_post_process.py  # Orchestrated pipeline
      services/
        ai_orchestrator.py   # Central AI orchestration
    __init__.py
  
  routers/                   # API endpoints (presentation layer)
  models/                    # SQLAlchemy models (persistence)
  schemas/                   # Pydantic schemas (DTOs)
  core/                      # Configuration
  main.py
```

## KAM Domain Entities

The KAM domain is the heart of the product, containing rich business logic:

### AccountStrategy
Represents the strategic approach for a key account with:
- Strategy type (growth, retention, expansion, recovery, maintenance)
- Objectives with priorities and deadlines
- Key initiatives tracking
- Success metrics
- Business logic: `calculate_health_score()`, `get_priority_objectives()`, `is_on_track()`

### StakeholderMap
Maps stakeholders within an account with:
- Stakeholder profiles (role, influence, support level)
- Relationship tracking
- Engagement strategies
- Business logic: `calculate_coverage_score()`, `get_key_decision_makers()`, `identify_gaps()`

### GrowthPlan
Manages growth objectives for an account with:
- Revenue and expansion targets
- Milestones and timelines
- Progress tracking
- Business logic: `get_revenue_progress()`, `calculate_overall_health()`, `get_overdue_objectives()`

### RelationshipRisk
Tracks and manages relationship risks with:
- Risk factors (category, severity, probability, impact)
- Mitigation plans
- Review schedules
- Business logic: `calculate_overall_risk_score()`, `get_critical_risks()`, `needs_assessment()`

### AccountObjective
Defines account-level objectives with:
- Timeframes (short, medium, long term)
- Categories (revenue, relationship, expansion, retention)
- Progress tracking
- Business logic: `calculate_progress_status()`, `is_overdue()`, `has_blockers()`

## AI Layer Architecture

The AI layer is designed as the motor of the KAM flow, not just a utility:

### Adapters
Abstract interface for AI providers with concrete implementations:
- `BaseAIAdapter`: Abstract base class defining the contract
- `OpenAIAdapter`: OpenAI implementation with GPT-4 and Whisper

### Prompts
Versioned prompt templates for each AI operation:
- `meeting_analysis.py`: Comprehensive meeting analysis
- `pain_points.py`: Pain points extraction
- `next_steps.py`: Next steps generation
- `followup_email.py`: Follow-up email generation
- `account_health.py`: Account health analysis
- `growth_opportunity.py`: Growth opportunity detection

### Pipelines
Reusable AI pipelines that encapsulate AI operations:
- `MeetingSummaryPipeline`: Analyzes meeting transcripts
- `PainPointsExtractionPipeline`: Extracts pain points from content
- `NextStepsGenerationPipeline`: Generates recommended next steps
- `FollowupEmailGenerationPipeline`: Generates follow-up emails
- `AccountHealthAnalysisPipeline`: Analyzes account health
- `GrowthOpportunityDetectionPipeline`: Detects growth opportunities
- `KAMMeetingPostProcessPipeline`: Orchestrated pipeline that chains multiple operations

### AI Orchestrator
Central service that provides a clean API for all AI operations:
- `analyze_meeting()`: Meeting analysis
- `extract_pain_points()`: Pain points extraction
- `generate_next_steps()`: Next steps generation
- `generate_followup_email()`: Email generation
- `analyze_account_health()`: Health analysis
- `detect_growth_opportunities()`: Opportunity detection
- `process_meeting_complete()`: Full post-meeting processing

## Security Hardening

Added validation for `order_by` parameter in BaseRepository to prevent SQL injection:
- Whitelist of allowed columns
- Validation before query execution
- Safe default behavior

## Design Principles

1. **Domain Isolation**: Business logic in domain entities, not in routers
2. **AI Decoupling**: AI operations through dedicated layer, not direct API calls
3. **Pipeline Pattern**: Reusable, composable AI pipelines
4. **Adapter Pattern**: Pluggable AI providers
5. **Orchestration**: Central orchestrator for complex AI workflows
6. **Rich Domain Models**: Entities with business logic, not just data containers

## Trade-offs

1. **More Files**: The new structure has more files, but each has a single responsibility
2. **Learning Curve**: Developers need to understand the layered architecture
3. **Initial Overhead**: Setting up the structure takes time, but pays off in maintainability

## Future Improvements

1. **Add More Domains**: Identity, Accounts, Meetings, Tasks domains
2. **Add Use Cases**: Explicit use case classes for complex operations
3. **Add Repositories**: Domain repositories with interfaces
4. **Add Events**: Domain events for cross-domain communication
5. **Add Caching**: Cache AI results for performance
6. **Add Monitoring**: Track AI pipeline performance and costs
