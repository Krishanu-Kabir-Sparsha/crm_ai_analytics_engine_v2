# -*- coding: utf-8 -*-
from odoo import models, api
import logging

_logger = logging.getLogger(__name__)

class AIConversionPrediction(models.AbstractModel):
    _name = 'ai.conversion.prediction'
    _description = 'AI Conversion Prediction Implementation'

    @api.model
    def run_prediction(self):
        """
        Executes Gradient Boosting to predict lead conversion probability.
        Output stored in crm.lead.ai_conversion_probability
        """
        _logger.info("Starting AI Conversion Prediction...")
        try:
            prediction_service = self.env['ai.prediction.service']
            prediction_service.predict_conversion_probability()
            _logger.info("AI Conversion Prediction completed successfully.")
            return True
        except Exception as e:
            _logger.error(f"Error during AI Conversion Prediction: {e}")
            return False
