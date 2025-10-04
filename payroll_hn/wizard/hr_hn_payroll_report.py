# -*- coding:utf-8 -*-
from odoo import _, api, fields, models

class HrHnPayrollReport(models.TransientModel):
    _name = 'hr.hn.payroll.report'
    _description = 'Hr HN Payroll Report'

    lot_id = fields.Many2one(string="Lote", comodel_name="hr.payslip.run")    
