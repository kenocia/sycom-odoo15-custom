# models/product_template.py
from odoo import models, fields

class ProductTemplate(models.Model):
    _inherit = 'product.template'

    def action_open_product_export_wizard(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Export Products',
            'view_mode': 'form',
            'res_model': 'product.export.wizard',
            'target': 'new',
            'context': self.env.context,
        }
