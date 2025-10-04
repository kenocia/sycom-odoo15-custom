from odoo import _, api, fields, models, tools
from odoo.exceptions import UserError

class BankTransactionLine(models.Model):
    _inherit = 'bank.transaction.line'

    can_be_reconciled = fields.Boolean(string="Conciliar facturas", default=False)
    reconciled = fields.Boolean(string="Conciliado", default=False, store=True)

    def action_open_manual_reconciliation_widget(self):
        self.ensure_one()

        if not self.partner_id:
            raise UserError(_("Los pagos sin un cliente/Proveedor no se pueden conciliar"))

        action_context = {'company_ids': self.movement_id.company_id.ids, 'partner_ids': self.partner_id.ids, 'active_id':self.movement_id.id, 'gs_bank_line':self.id, 'gs_bank':True}
        return {
            'type': 'ir.actions.client',
            'tag': 'manual_reconciliation_view',
            'context': action_context,
        }



class Bank(models.Model):
    _inherit = 'bank'

    #Button Set to Draft
    def action_set_to_draft(self):
        for line in self.line_ids:
            line.write({'reconciled':False})
        self.state='draft'