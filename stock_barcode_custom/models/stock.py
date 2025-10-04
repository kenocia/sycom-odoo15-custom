from odoo import api, models, fields, _
import logging
_logger = logging.getLogger(__name__)

class Picking(models.Model):
    _inherit = "stock.picking"

    def print_picking_custom(self):
        return self.env.ref('stock.action_report_picking').report_action(self)

class StockMove(models.Model):
    _inherit = "stock.move"

    product_serie = fields.Char(string='Serie', )

    # Sobrescribe el método write para actualizar el user_id en las líneas
    def write(self, vals):
        res = super().write(vals)
        if 'user_id' in vals:
            for move in self:
                move.mapped('move_line_ids').write({'user_id': vals['user_id']})
        return res

class StockMoveLine(models.Model):
    _inherit = "stock.move.line"

    product_serie = fields.Char(string='Serie' )
    user_id = fields.Many2one('res.users', string='Responsable', related='move_id.picking_id.user_id', store=True, readonly=False)

    def write(self, vals):
        res = super().write(vals)
        for line in self:
            line.move_id.product_serie = line.product_serie
        return res
    
    def write(self, vals):
        res = super(StockMoveLine, self).write(vals)
        if 'user_id' in vals:
            for line in self:
                line.move_id.picking_id.user_id = vals['user_id']
        return res