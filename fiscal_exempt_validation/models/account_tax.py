from odoo import models, fields

class AccountTax(models.Model):
    _inherit = 'account.tax'

    impuesto_exonerado = fields.Boolean(string='Impuesto Cliente Exonerado')