# -*- coding: utf-8 -*-
from odoo import models, fields

class CrmLead(models.Model):
    _inherit = 'crm.lead'

    ai_lead_quality_cluster = fields.Selection([
        ('high', 'High Quality Lead'),
        ('medium', 'Medium Quality Lead'),
        ('low', 'Low Quality Lead')
    ], string="AI Lead Quality Cluster", readonly=True, help="Calculated via AI Lead Clustering (K-Means)")

    ai_conversion_probability = fields.Float(
        string="AI Conversion Probability", 
        readonly=True, 
        help="Calculated via Gradient Boosting Model"
    )

    ai_pipeline_risk_score = fields.Float(
        string="AI Pipeline Risk Score", 
        readonly=True, 
        help="Calculated via Random Forest Model"
    )

    ai_revenue_forecast = fields.Float(
        string="AI Revenue Forecast", 
        readonly=True, 
        help="Calculated via Time Series Forecasting Model"
    )
