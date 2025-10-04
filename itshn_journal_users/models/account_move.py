from odoo import models, api

class AccountMove(models.Model):
    _inherit = 'account.move'

    @api.model
    def create(self, vals):
        user = self.env.user
        # Asignar el diario predeterminado del usuario solo para facturas
        if user.journal_id and vals['move_type'] in ['out_invoice', 'out_refund']:
            vals['journal_id'] = user.journal_id.id
        return super(AccountMove, self).create(vals)
