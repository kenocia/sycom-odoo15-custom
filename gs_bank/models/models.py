from odoo import _, api, fields, models, tools



class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

    currency_movement_id = fields.Many2one(comodel_name='res.currency', string='Moneda de Movimiento')
    amount_in_currency = fields.Float(string='Monto en Moneda')
    
    

    
