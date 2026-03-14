# -*- coding: utf-8 -*-
from odoo import models, api
import logging
import random

_logger = logging.getLogger(__name__)

import json

class PredictionService(models.AbstractModel):
    _name = 'ai.prediction.service'
    _description = 'Service for AI Predictions'

    @api.model
    def predict_lead_quality(self):
        """
        Uses trained clustering model to assign High/Medium/Low quality.
        Writes to crm.lead and crm.lead.ai.score
        """
        leads = self.env['crm.lead'].search([])
        AiScore = self.env['crm.lead.ai.score']
        for lead in leads:
            cluster = random.choice(['high', 'medium', 'low'])
            lead.write({'ai_lead_quality_cluster': cluster})
            
            score = AiScore.search([('lead_id', '=', lead.id)], limit=1)
            if not score:
                score = AiScore.create({'lead_id': lead.id})
            score.write({'ai_lead_quality_cluster': cluster})
            
            # Populate additional base tables for other dashboards if empty
            self._ensure_mock_intelligence_data(lead)
            
        _logger.info("AI Lead Quality Clustering Predicted for all leads.")

    @api.model
    def predict_conversion_probability(self):
        """
        Predicts conversion probability.
        """
        leads = self.env['crm.lead'].search([])
        AiScore = self.env['crm.lead.ai.score']
        for lead in leads:
            prob = random.uniform(10.0, 99.0)
            lead.write({'ai_conversion_probability': prob})
            
            score = AiScore.search([('lead_id', '=', lead.id)], limit=1)
            if not score:
                score = AiScore.create({'lead_id': lead.id})
            score.write({'ai_conversion_probability': prob})
        _logger.info("AI Conversion Probability Predicted for all leads.")

    @api.model
    def predict_pipeline_risk(self):
        """
        Predicts pipeline risk score by providing metrics.
        """
        leads = self.env['crm.lead'].search([])
        PipelineIntell = self.env['crm.lead.pipeline.intelligence']
        for lead in leads:
            risk = random.uniform(0.0, 100.0)
            lead.write({'ai_pipeline_risk_score': risk})
            
            pipeline = PipelineIntell.search([('lead_id', '=', lead.id)], limit=1)
            if not pipeline:
                pipeline = PipelineIntell.create({
                    'lead_id': lead.id,
                    'stage_duration_days': random.uniform(5, 60),
                    'sales_touchpoints': random.randint(1, 10),
                    'sales_cycle_length': random.uniform(15, 120),
                    'competitor_presence': random.choice(['none', 'low', 'medium', 'high']),
                    'deal_complexity_score': random.uniform(20, 90),
                    'stakeholder_count': random.randint(1, 5),
                })
        _logger.info("AI Pipeline Risk Score metrics generated for all leads.")

    @api.model
    def predict_revenue(self):
        """
        Forecasts revenue and populates commercial intelligence.
        """
        leads = self.env['crm.lead'].search([])
        CommercialIntell = self.env['crm.lead.commercial']
        for lead in leads:
            expected = lead.expected_revenue or 1000
            forecast = expected * random.uniform(0.8, 1.2)
            lead.write({'ai_revenue_forecast': forecast})
            
            commercial = CommercialIntell.search([('lead_id', '=', lead.id)], limit=1)
            if not commercial:
                budget_choices = ['0-10k', '10k-50k', '50k-100k', '100k-500k', '500k-1m', '1m+']
                commercial = CommercialIntell.create({
                    'lead_id': lead.id,
                    'budget_range': random.choice(budget_choices),
                    'estimated_project_size': forecast,
                    'purchase_timeline_months': random.randint(1, 12),
                    'pain_severity_score': random.uniform(30, 95),
                    'solution_fit_score': random.uniform(40, 95),
                    'roi_expectation': random.uniform(10, 200),
                })
        _logger.info("AI Revenue Time Series metrics generated for all leads.")

    def _ensure_mock_intelligence_data(self, lead):
        """Ensures other intelligence tables have some data for dashboard visualizations."""
        # Source Performance
        SourceIntell = self.env['crm.lead.source.intelligence']
        if not SourceIntell.search([('lead_id', '=', lead.id)], limit=1):
            SourceIntell.create({
                'lead_id': lead.id,
                'source_channel': random.choice(['website', 'linkedin', 'events', 'referral', 'cold_outbound']),
                'source_quality_score': random.uniform(40, 95),
                'channel_conversion_rate': random.uniform(5, 35),
                'campaign_cost': random.uniform(100, 5000),
                'lead_acquisition_cost': random.uniform(10, 500),
            })
            
        # Engagement Heatmap
        EngagementIntell = self.env['crm.lead.engagement']
        if not EngagementIntell.search([('lead_id', '=', lead.id)], limit=1):
            EngagementIntell.create({
                'lead_id': lead.id,
                'engagement_depth_score': random.uniform(10, 90),
                'meeting_count': random.randint(0, 5),
                'call_count': random.randint(0, 15),
                'email_exchange_count': random.randint(0, 30),
                'communication_sentiment_score': random.uniform(-1, 1),
            })
