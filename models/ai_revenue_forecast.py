# -*- coding: utf-8 -*-
from odoo import models, api
import logging

_logger = logging.getLogger(__name__)

class AIRevenueForecast(models.AbstractModel):
    _name = 'ai.revenue.forecast'
    _description = 'AI Revenue Forecasting Implementation'

    @api.model
    def run_forecast(self):
        """
        Executes Time Series Forecasting for revenue estimation.
        Output stored in crm.lead.ai_revenue_forecast
        """
        _logger.info("Starting AI Revenue Forecasting...")
        try:
            prediction_service = self.env['ai.prediction.service']
            prediction_service.predict_revenue()
            _logger.info("AI Revenue Forecasting completed successfully.")
            return True
        except Exception as e:
            _logger.error(f"Error during AI Revenue Forecasting: {e}")
            return False
