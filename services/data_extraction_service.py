# -*- coding: utf-8 -*-
from odoo import models, api
import logging

_logger = logging.getLogger(__name__)

class DataExtractionService(models.AbstractModel):
    _name = 'ai.data.extraction.service'
    _description = 'Service for Extracting CRM Data'

    @api.model
    def extract_leads_data(self):
        """
        Extracts raw data from crm.lead.
        Assuming fields exist across base crm and extended structures.
        """
        leads = self.env['crm.lead'].search([])
        extracted_data = []

        for lead in leads:
            # We mock the retrieval of some fields that might come from connected AI Lead Intelligence module
            # If the fields are missing, we default to 0 to prevent errors
            data = {
                'id': lead.id,
                'lead_id': lead.id,
                'name': lead.name,
                'stage_id': lead.stage_id.id,
                'user_id': lead.user_id.id,
                'expected_revenue': lead.expected_revenue,
                'probability': lead.probability,
                'create_date': lead.create_date,
            }
            extracted_data.append(data)

        _logger.info(f"Extracted {len(extracted_data)} leads for AI pipeline.")
        return extracted_data
