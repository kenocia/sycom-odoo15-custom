# -*- coding: utf-8 -*-
# Part of SysNeo. See LICENSE file for full copyright and licensing details.

from odoo import _, api, exceptions, fields, models
from odoo.exceptions import UserError, ValidationError

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    employee_id = fields.Many2one('hr.employee', string='Empleado')
    
    def _prepare_invoice(self):
        invoice_vals = super()._prepare_invoice()
        invoice_vals['employee_id'] = self.employee_id.id
        return invoice_vals