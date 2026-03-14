# -*- coding: utf-8 -*-
from odoo import models, fields, api
import logging

_logger = logging.getLogger(__name__)

class AIDataPipeline(models.Model):
    _name = 'ai.data.pipeline'
    _description = 'AI Data Pipeline Engine'

    name = fields.Char(string="Pipeline Name", required=True, default="Standard Data Pipeline")
    last_run = fields.Datetime(string="Last Run")
    status = fields.Selection([
        ('draft', 'Draft'),
        ('running', 'Running'),
        ('done', 'Completed'),
        ('error', 'Error')
    ], default='draft', string="Status")

    def run_pipeline(self):
        self.ensure_one()
        self.status = 'running'
        try:
            raw_data = self.extract_crm_data()
            clean_data = self.clean_data(raw_data)
            features = self.build_feature_dataset(clean_data)
            self.store_feature_vectors(features)
            self.last_run = fields.Datetime.now()
            self.status = 'done'
        except Exception as e:
            _logger.error(f"Pipeline error: {e}")
            self.status = 'error'

    def extract_crm_data(self):
        """
        Extracts raw data from CRM leads and related tables.
        This relies on the Data Extraction Service.
        """
        service = self.env['ai.data.extraction.service']
        return service.extract_leads_data()

    def clean_data(self, data):
        """
        Basic data cleaning logic.
        """
        # A full cleaning logic would handle missing values etc.
        # This will be delegated partially to Pandas in the training/prediction services,
        # but here we ensure basic sanity.
        cleaned = [d for d in data if d.get('id')]
        return cleaned

    def build_feature_dataset(self, data):
        """
        Construct AI-ready features.
        """
        service = self.env['ai.feature.engineering.service']
        return service.generate_features(data)

    def store_feature_vectors(self, feature_data):
        """
        Stores the resulting features in crm.lead.feature.vector.
        """
        vector_model = self.env['crm.lead.feature.vector']
        for row in feature_data:
            lead_id = row.get('lead_id')
            existing = vector_model.search([('lead_id', '=', lead_id)], limit=1)
            vals = {
                'lead_id': lead_id,
                'engagement_score': row.get('engagement_score', 0.0),
                'behavior_score': row.get('behavior_score', 0.0),
                'pipeline_velocity': row.get('pipeline_velocity', 0.0),
                'lead_health_score': row.get('lead_health_score', 0.0),
                'revenue_potential_score': row.get('revenue_potential_score', 0.0),
                'sales_cycle_speed': row.get('sales_cycle_speed', 0.0),
                'deal_complexity': row.get('deal_complexity', 0.0),
                'stakeholder_count': row.get('stakeholder_count', 0),
                'stage_duration': row.get('stage_duration', 0.0),
                'touchpoints': row.get('touchpoints', 0),
            }
            if existing:
                existing.write(vals)
            else:
                vector_model.create(vals)
        return True
