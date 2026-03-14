# -*- coding: utf-8 -*-
from odoo import models, fields, api

class AIModelRegistry(models.Model):
    _name = 'ai.model.registry'
    _description = 'AI Model Registry'
    _order = 'training_date desc'

    model_name = fields.Char(string="Model Name", required=True)
    model_type = fields.Selection([
        ('clustering', 'Clustering'),
        ('classification', 'Classification'),
        ('regression', 'Regression'),
        ('timeseries', 'Time Series Forecasting'),
        ('other', 'Other')
    ], string="Model Type", required=True)
    
    training_date = fields.Datetime(string="Training Date", default=fields.Datetime.now)
    training_dataset_size = fields.Integer(string="Training Dataset Size", help="Number of records used for training")
    model_version = fields.Char(string="Model Version", default="1.0")
    model_accuracy = fields.Float(string="Model Accuracy", help="Accuracy score (e.g., R2, F1-score, Silhouette score)")
    model_file_path = fields.Char(string="Model File Path", help="Path or binary storage reference for the serialized model (joblib/pickle)")
    
    active = fields.Boolean(default=True, string="Active")
    notes = fields.Text(string="Notes")
    
    @api.model
    def register_model(self, name, model_type, size, version, accuracy, path):
        # Inactivate previous models of the same name to keep the latest as active
        previous = self.search([('model_name', '=', name)])
        previous.write({'active': False})
        
        return self.create({
            'model_name': name,
            'model_type': model_type,
            'training_dataset_size': size,
            'model_version': version,
            'model_accuracy': accuracy,
            'model_file_path': path,
            'active': True
        })
