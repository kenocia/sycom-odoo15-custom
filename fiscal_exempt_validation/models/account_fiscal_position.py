from odoo import models, fields

class AccountFiscalPosition(models.Model):
    _inherit = 'account.fiscal.position'

    posicion_exonerada = fields.Boolean(string='Posición Fiscal Cliente Exonerado')