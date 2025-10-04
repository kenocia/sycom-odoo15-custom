from odoo import _, api, fields, models, tools

class WizardReportBankMovements(models.TransientModel):
    _name = 'wizard.report.bank.movements'
    _description = 'Wizard Report Bank Movements'

    date_from = fields.Date(string='Date From', required=True)
    date_to = fields.Date(string='Date To', required=True)
    journal_id = fields.Many2one('account.journal', string='Journal')
    
    type_transaction = fields.Selection([
        ('debit', 'Debito'),
        ('credit', 'Credito'),
        ('transference', 'Transferencia'),
        ('deposit', 'Deposito'),
        ('check', 'Cheque'),

    ], string='Tipo de Transaccion')

    def print_report(self):
        data = {
            'ids': self.ids,
            'model': self._name,
            'form': {
                'date_from': self.date_from,
                'date_to': self.date_to,
                'journal_id': self.journal_id.id,
                'type_transaction': self.type_transaction,
            },
        }
        return self.env.ref('gs_bank.action_employee_bank_movements_report_xls').report_action(self, data=data)