from odoo import models, fields, api

class HrHnBenefitDeductionInherit(models.Model):
    _inherit="hr.hn.benefit.deduction"
    
    # Campos de horas extra
    is_hour_extra = fields.Boolean(string="Es hora extra", related="rule_id.is_hour_extra")
    hour_quantity = fields.Float(string="Cantidad de horas")
    apply_in_week = fields.Selection(string="Aplicar en semana", selection="_week_selection", default="all")
    
    
    @api.model
    def _week_selection(self):
        list = [('all','Todas las semanas'),('week1','Semana 1'),('week2','Semana 2'),('week3','Semana 3'),('week4','Semana 4')]
        return list