# -*- coding: utf-8 -*-
from odoo import models, api
import logging

_logger = logging.getLogger(__name__)

class AIPipelineRiskModel(models.AbstractModel):
    _name = 'ai.pipeline.risk.model'
    _description = 'AI Pipeline Risk Detection Implementation'

    @api.model
    def run_risk_analysis(self):
        """
        Executes Random Forest to detect pipeline risks.
        Output stored in crm.lead.ai_pipeline_risk_score
        """
        _logger.info("Starting AI Pipeline Risk Analysis...")
        try:
            prediction_service = self.env['ai.prediction.service']
            prediction_service.predict_pipeline_risk()
            _logger.info("AI Pipeline Risk Analysis completed successfully.")
            return True
        except Exception as e:
            _logger.error(f"Error during AI Pipeline Risk Analysis: {e}")
            return False
