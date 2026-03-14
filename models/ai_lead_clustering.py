# -*- coding: utf-8 -*-
from odoo import models, api
import logging

_logger = logging.getLogger(__name__)

class AILeadClustering(models.AbstractModel):
    _name = 'ai.lead.clustering'
    _description = 'AI Lead Clustering Implementation'

    @api.model
    def run_clustering(self):
        """
        Executes K-means clustering to classify leads.
        Process: load feature dataset -> normalize features -> run clustering -> classify leads.
        Output clusters stored in crm.lead.ai_lead_quality_cluster
        """
        _logger.info("Starting AI Lead Clustering...")
        try:
            prediction_service = self.env['ai.prediction.service']
            prediction_service.predict_lead_quality()
            _logger.info("AI Lead Clustering completed successfully.")
            return True
        except Exception as e:
            _logger.error(f"Error during AI Lead Clustering: {e}")
            return False
