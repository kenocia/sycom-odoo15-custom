from odoo import api, models, fields
from datetime import datetime

class ReservedQty(models.TransientModel):
    _name = "reserved.qty"
    _description = "Reserved the quantity"

    qty_reserve = fields.Float('Quantity to Reserved')
    date_reserve = fields.Date(string='Date Reserved', default= datetime.today())


    def reserved_qty_change(self):
        res = {}
        if self.env.context.get('active_id'):
            print('This is active id line 1')
            move = self.env['stock.move'].browse(self.env.context.get('active_id'))
            if move.exists():
                res.update({'qty_reserve': move.forecast_availability})
                res.update({'date_reserve': move.date_reserved})
                move.filtered(lambda x: x.state not in ('done', 'cancel'))._do_unreserve()
                move.to_reserve = self.qty_reserve
                move.forecast_availability = self.qty_reserve
                move.date_reserved = self.date_reserve
                move.action_reserve()



