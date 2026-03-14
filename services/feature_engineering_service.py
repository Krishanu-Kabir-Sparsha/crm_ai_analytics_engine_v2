# -*- coding: utf-8 -*-
from odoo import models, api
import random

class FeatureEngineeringService(models.AbstractModel):
    _name = 'ai.feature.engineering.service'
    _description = 'Service for Generating AI Features'

    @api.model
    def generate_features(self, raw_data):
        """
        Transform raw extracted CRM data into AI feature vectors.
        In a real scenario, this would compute times, aggregations, and derive complexity.
        Here we generate mock approximations based on basic data to ensure the pipeline runs.
        """
        features = []
        for raw in raw_data:
            # Generate simulated features based on the lead for analytic illustration
            # If the base module crm_ai_lead_intelligence_pro was loaded, we'd read it directly.
            feature = {
                'lead_id': raw['lead_id'],
                'engagement_score': random.uniform(0, 100),
                'behavior_score': random.uniform(0, 100),
                'pipeline_velocity': random.uniform(1, 30),  # Days per stage
                'lead_health_score': random.uniform(0, 100),
                'revenue_potential_score': min((raw.get('expected_revenue', 0) / 1000) * random.uniform(0.5, 1.5), 100),
                'sales_cycle_speed': random.uniform(10, 90), # Total days
                'deal_complexity': random.uniform(1, 10),
                'stakeholder_count': random.randint(1, 5),
                'stage_duration': random.uniform(1, 15),
                'touchpoints': random.randint(1, 50),
            }
            features.append(feature)
            
        return features
