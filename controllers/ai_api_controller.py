# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request
import logging
from datetime import datetime, timedelta

_logger = logging.getLogger(__name__)


class AiApiController(http.Controller):

    @http.route('/api/ai/dashboard_data', type='json', auth='user')
    def api_dashboard_data(self, **kwargs):
        """Single endpoint returning all dashboard data for efficiency"""
        Lead = request.env['crm.lead']
        leads = Lead.search([])
        total_leads = len(leads)

        # ── Cluster Distribution ──
        clusters = {'high': 0, 'medium': 0, 'low': 0, 'unassigned': 0}
        for lead in leads:
            cluster = lead.ai_lead_quality_cluster
            if cluster in clusters:
                clusters[cluster] += 1
            else:
                clusters['unassigned'] += 1

        # ── Conversion & Stage Funnel ──
        scored_leads = leads.filtered(lambda l: l.ai_conversion_probability > 0)
        avg_prob = 0
        if scored_leads:
            avg_prob = sum(scored_leads.mapped('ai_conversion_probability')) / len(scored_leads)

        stage_groups = {}
        for lead in leads:
            stage_name = lead.stage_id.name if lead.stage_id else 'Unknown'
            if stage_name not in stage_groups:
                stage_groups[stage_name] = {'count': 0, 'total_prob': 0.0, 'total_revenue': 0.0}
            stage_groups[stage_name]['count'] += 1
            stage_groups[stage_name]['total_prob'] += lead.ai_conversion_probability or 0.0
            stage_groups[stage_name]['total_revenue'] += lead.expected_revenue or 0.0

        stages = []
        for name, vals in stage_groups.items():
            avg_p = vals['total_prob'] / vals['count'] if vals['count'] > 0 else 0
            stages.append({
                'name': name,
                'count': vals['count'],
                'avg_probability': avg_p,
                'total_revenue': vals['total_revenue'],
            })
        stages.sort(key=lambda s: s['count'], reverse=True)

        # Score distribution buckets
        bins = ['0-20%', '20-40%', '40-60%', '60-80%', '80-100%']
        score_counts = [0, 0, 0, 0, 0]
        for lead in leads:
            prob = (lead.ai_conversion_probability or 0) * 100
            if prob < 20:
                score_counts[0] += 1
            elif prob < 40:
                score_counts[1] += 1
            elif prob < 60:
                score_counts[2] += 1
            elif prob < 80:
                score_counts[3] += 1
            else:
                score_counts[4] += 1

        # ── Pipeline Risk ──
        high_risk_count = 0
        risk_by_stage = {}
        for lead in leads:
            stage_name = lead.stage_id.name if lead.stage_id else 'Unknown'
            if stage_name not in risk_by_stage:
                risk_by_stage[stage_name] = {'high_risk': 0, 'medium_risk': 0, 'low_risk': 0}
            risk = lead.ai_pipeline_risk_score or 0
            if risk > 75:
                risk_by_stage[stage_name]['high_risk'] += 1
                high_risk_count += 1
            elif risk > 40:
                risk_by_stage[stage_name]['medium_risk'] += 1
            else:
                risk_by_stage[stage_name]['low_risk'] += 1

        risk_stage_list = [{'name': k, **v} for k, v in risk_by_stage.items()]

        # ── Revenue Forecast ──
        total_forecast = sum(leads.mapped('ai_revenue_forecast'))
        total_pipeline_value = sum(leads.mapped('expected_revenue'))

        # Monthly revenue breakdown (actual from won deals, last 6 months)
        today = datetime.today()
        months = []
        actual_revenue = []
        for i in range(5, -1, -1):
            month_date = today - timedelta(days=30 * i)
            month_start = month_date.replace(day=1)
            if i > 0:
                next_month = (month_date + timedelta(days=32)).replace(day=1)
            else:
                next_month = (today + timedelta(days=32)).replace(day=1)
            months.append(month_start.strftime('%b %Y'))
            won_leads = Lead.search([
                ('stage_id.is_won', '=', True),
                ('date_closed', '>=', month_start.strftime('%Y-%m-%d')),
                ('date_closed', '<', next_month.strftime('%Y-%m-%d')),
            ])
            actual_revenue.append(sum(won_leads.mapped('expected_revenue')) or 0)

        # ── Top Risk Leads ──
        top_risk_leads = Lead.search(
            [('ai_pipeline_risk_score', '>', 40)],
            order='ai_pipeline_risk_score desc',
            limit=8,
        )
        risk_leads_data = [{
            'name': lead.name or 'Untitled',
            'stage': lead.stage_id.name if lead.stage_id else '--',
            'risk_score': lead.ai_pipeline_risk_score or 0,
            'expected_revenue': lead.expected_revenue or 0,
        } for lead in top_risk_leads]

        # If no risk leads, show top leads by revenue instead
        if not risk_leads_data:
            top_leads = Lead.search(
                [('expected_revenue', '>', 0)],
                order='expected_revenue desc',
                limit=8,
            )
            risk_leads_data = [{
                'name': lead.name or 'Untitled',
                'stage': lead.stage_id.name if lead.stage_id else '--',
                'risk_score': lead.ai_pipeline_risk_score or 0,
                'expected_revenue': lead.expected_revenue or 0,
            } for lead in top_leads]

        # ── Model Health ──
        ModelRegistry = request.env['ai.model.registry']
        models_data = []
        for m in ModelRegistry.search([('active', '=', True)], limit=10):
            models_data.append({
                'name': m.model_name,
                'type': m.model_type,
                'accuracy': m.model_accuracy,
                'version': m.model_version,
                'training_date': m.training_date.isoformat() if m.training_date else None,
            })

        return {
            'total_leads': total_leads,
            'total_pipeline_value': total_pipeline_value,
            'clusters': clusters,
            'conversion': {
                'average_probability': avg_prob,
                'stages': stages,
                'score_distribution': {'bins': bins, 'counts': score_counts},
            },
            'risk': {
                'high_risk_leads': high_risk_count,
                'by_stage': risk_stage_list,
            },
            'forecast': {
                'total_forecasted_revenue': total_forecast,
                'months': months,
                'actual_revenue': actual_revenue,
            },
            'top_risk_leads': risk_leads_data,
            'models': models_data,
        }
