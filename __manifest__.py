{
    'name': 'AI CRM Analytics Engine',
    'version': '18.0.1.0.0',
    'summary': 'AI Analytics Engine + Visualization Layer for CRM Data',
    'description': """
        Develops an AI ecosystem within Odoo CRM that handles data extraction,
        feature engineering, ML model training, and predictions for lead
        clustering, conversion probability, pipeline risk, and revenue forecasting.
    """,
    'category': 'Sales/CRM',
    'author': 'Antigravity',
    'depends': [
        'base',
        'crm',
        'sales_team',
        'web',
        'mail',
        'crm_ai_lead_intelligence_pro_v1',
    ],
    'data': [
        'security/security_groups.xml',
        'security/ir.model.access.csv',
        'data/scheduled_jobs.xml',
        'views/crm_ai_analytics_dashboard.xml',
        'views/crm_ai_model_dashboard.xml',
        'views/crm_lead_ai_views.xml',
        'views/crm_ai_menu.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'https://cdn.plot.ly/plotly-latest.min.js',
            'crm_ai_analytics_engine_v2/static/src/js/ai_dashboard.js',
            'crm_ai_analytics_engine_v2/static/src/xml/ai_dashboard_templates.xml',
            'crm_ai_analytics_engine_v2/static/src/css/ai_dashboard.css',
        ],
    },
    'pre_init_hook': '_pre_init_hook',
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
