# -*- coding: utf-8 -*-
from odoo import models, fields


class CRMLeadFeatureVectorExtended(models.Model):
    _inherit = 'crm.lead.feature.vector'

    # Extended feature fields (added on top of the base model from crm_ai_lead_intelligence_pro_v1)
    engagement_score = fields.Float(string="Engagement Score")
    behavior_score = fields.Float(string="Behavior Score")
    pipeline_velocity = fields.Float(string="Pipeline Velocity (Days/Stage)")
    lead_health_score = fields.Float(string="Lead Health Score")
    revenue_potential_score = fields.Float(string="Revenue Potential Score")
    sales_cycle_speed = fields.Float(string="Sales Cycle Speed")

    deal_complexity = fields.Float(string="Deal Complexity")
    stakeholder_count = fields.Integer(string="Stakeholder Count")
    stage_duration = fields.Float(string="Stage Duration")
    touchpoints = fields.Integer(string="Touchpoints")

    last_updated = fields.Datetime(string="Last Updated", default=fields.Datetime.now)
