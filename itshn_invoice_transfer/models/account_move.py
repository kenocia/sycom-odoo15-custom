from odoo import models, fields, api

class AccountMove(models.Model):
    _inherit = 'account.move'

    first_delivery_order_number = fields.Char(string='First Delivery Order Number')

    @api.model_create_multi
    def create(self, vals_list):
        moves = super(AccountMove, self).create(vals_list)
        for move in moves:
            sale_order = move.invoice_line_ids.mapped('sale_line_ids.order_id')
            if sale_order:
                delivery_orders = sale_order.picking_ids.filtered(lambda p: p.state == 'done')
                if delivery_orders:
                    first_delivery_order = delivery_orders.sorted('date_done')[0]
                    move.first_delivery_order_number = first_delivery_order.name
        return moves
