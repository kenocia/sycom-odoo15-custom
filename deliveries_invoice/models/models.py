from odoo import models, fields, api

class AccountMove(models.Model):
    _inherit = 'account.move'
    
    delivery_order_number = fields.Char(string="Número de Entrega", compute="_compute_delivery_number", store=True)

    @api.depends('invoice_origin')
    def _compute_delivery_number(self):
        for record in self:
            sale_order = self.env['sale.order'].search([('name', '=', record.invoice_origin)], limit=1)
            if sale_order and sale_order.picking_ids:
                record.delivery_order_number = sale_order.picking_ids[0].name  # Esto asume que solo quieres el primer número de entrega.
            else:
                record.delivery_order_number = False
