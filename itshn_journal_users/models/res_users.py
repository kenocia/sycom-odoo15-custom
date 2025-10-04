from odoo import fields, models

class ResUsers(models.Model):
    _inherit = 'res.users'

    journal_id = fields.Many2one('account.journal', string='Diario Predeterminado')
