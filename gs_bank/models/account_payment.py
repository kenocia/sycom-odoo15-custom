from odoo import _, api, fields, models, tools
from odoo.exceptions import UserError

class AccountPayment(models.Model):
    _inherit = 'account.payment'

    # Add a new field 'type_transaction' to store the type of transaction
    type_transaction = fields.Selection([
        ('debit', 'Debito'),
        ('credit', 'Credito'),
        ('transference', 'Transferencia'),
        ('deposit', 'Deposito'),
        ('check', 'Cheque'),

    ], string='Tipo de Transaccion')    

    # sequence_generated
    sequence_generated = fields.Boolean(string='Secuencia Generada', default=False)
    
    # Override the 'action_post' method to generate a sequence number for a payment
    def action_post(self):
        res = super(AccountPayment, self).action_post()
        if self.type_transaction and not self.sequence_generated:
            self.set_bank_name()

        return res

    # Generate a sequence number based on the payment type and the journal configuration
    def set_bank_name(self):
        if self.type_transaction == 'debit' and self.journal_id:
            seq = self.journal_id.debit_sequence_id
            if seq:
                self.move_id.name = seq._next()
                self.sequence_generated = True
            else:
                raise UserError('No hay una sequencia configurada para el tipo de transaccion en el diario actual.')

        if self.type_transaction == 'credit' and self.journal_id:
            seq = self.journal_id.credit_sequence_id
            if seq:
                self.move_id.name = seq._next()
                self.sequence_generated = True
            else:
                raise UserError('No hay una sequencia configurada para el tipo de transaccion en el diario actual.')

        if self.type_transaction == 'transference' and self.journal_id:
            seq = self.journal_id.transference_sequence_id
            if seq:
                self.move_id.name = seq._next()
                self.sequence_generated = True
            else:
                raise UserError('No hay una sequencia configurada para el tipo de transaccion en el diario actual.')

        if self.type_transaction == 'deposit' and self.journal_id:
            seq = self.journal_id.deposit_sequence_id
            if seq:
                self.move_id.name = seq._next()
                self.sequence_generated = True
            else:
                raise UserError('No hay una sequencia configurada para el tipo de transaccion en el diario actual.')

        if self.type_transaction == 'check' and self.journal_id:
            seq = self.journal_id.cheq_sequence_id
            if seq:
                self.move_id.name = seq._next()
                self.sequence_generated = True
            else:
                raise UserError('No hay una sequencia configurada para el tipo de transaccion en el diario actual.')   


class AccountPaymentRegister(models.TransientModel):
    _inherit = 'account.payment.register'
    
    # Add a new field 'type_transaction' to store the type of transaction
    type_transaction = fields.Selection([
        ('debit', 'Debito'),
        ('transference', 'Transferencia'),
        ('check', 'Cheque'),

    ], string='Tipo de Transaccion')    

    # Add new fields to store the sequence number and sequence id
    sequence_number = fields.Char(string='')
    sequence_id = fields.Many2one(comodel_name='ir.sequence', string='sequence id')
    
    # Onchange method to get the next number for a particular transaction type
    @api.onchange('type_transaction','journal_id')
    def _onchange_type_transaction(self):
        if self.type_transaction == 'debit' and self.journal_id:
            seq = self.journal_id.debit_sequence_id
            if seq:
                self.sequence_id = seq
                self.sequence_number = seq.prefix + '%%0%sd' % seq.padding % seq.number_next_actual
            else:
                self.sequence_number = 'No hay una sequencia configurada para el tipo de transaccion en el diario actual.'

        if self.type_transaction == 'credit' and self.journal_id:
            seq = self.journal_id.credit_sequence_id
            if seq:
                self.sequence_id = seq
                self.sequence_number = seq.prefix + '%%0%sd' % seq.padding % seq.number_next_actual
            else:
                self.sequence_number = 'No hay una sequencia configurada para el tipo de transaccion en el diario actual.'

        if self.type_transaction == 'transference' and self.journal_id:
            seq = self.journal_id.transference_sequence_id
            if seq:
                self.sequence_id = seq
                self.sequence_number = seq.prefix + '%%0%sd' % seq.padding % seq.number_next_actual
            else:
                self.sequence_number = 'No hay una sequencia configurada para el tipo de transaccion en el diario actual.'

        if self.type_transaction == 'deposit' and self.journal_id:
            seq = self.journal_id.deposit_sequence_id
            if seq:
                self.sequence_id = seq
                self.sequence_number = seq.prefix + '%%0%sd' % seq.padding % seq.number_next_actual
            else:
                self.sequence_number = 'No hay una sequencia configurada para el tipo de transaccion en el diario actual.'

        if self.type_transaction == 'check' and self.journal_id:
            seq = self.journal_id.cheq_sequence_id
            if seq:
                self.sequence_id = seq
                self.sequence_number = seq.prefix + '%%0%sd' % seq.padding % seq.number_next_actual
            else:
                self.sequence_number = 'No hay una sequencia configurada para el tipo de transaccion en el diario actual.'        



    # Override the '_create_payment_vals_from_wizard' method to add the new field 'type_transaction' to the payment
    def _create_payment_vals_from_wizard(self):
        res = super(AccountPaymentRegister, self)._create_payment_vals_from_wizard()
        if self.type_transaction:
            res.update({'type_transaction': self.type_transaction})

        # The inbound payment type is used for deposits
        if self.payment_type == 'inbound':
            res.update({'type_transaction': 'deposit'})

        return res