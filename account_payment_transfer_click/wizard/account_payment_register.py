# -*- coding: utf-8 -*-
# Part of SysNeo. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api, _
from odoo.exceptions import UserError

class AccountPaymentRegister(models.TransientModel):
    _inherit = 'account.payment.register'
    
    reference_transfer_click = fields.Char(string="Referencia")
    is_transfer = fields.Boolean(string="Es Transferencia", related='journal_id.is_transfer')
    is_click_purchase = fields.Boolean(string="Es Compra Click", related='journal_id.is_click_purchase')
    
    def _create_payment_vals_from_batch(self, batch_result):
        payment_vals = super(AccountPaymentRegister, self)._create_payment_vals_from_batch(batch_result)
        payment_vals['reference_transfer_click'] = self.reference_transfer_click
        return payment_vals
    
    def _create_payment_vals_from_wizard(self):
        payment_vals = super(AccountPaymentRegister, self)._create_payment_vals_from_wizard()
        payment_vals['reference_transfer_click'] = self.reference_transfer_click
        return payment_vals
    
    def validate_reference_transfer_click(self):
        if not (self.is_transfer or self.is_click_purchase):
            return
        
        if not self.reference_transfer_click:
            raise UserError("Usted debe ingresar la referencia de la transferencia o compra click")
    
    def action_create_payments(self):
        self.validate_reference_transfer_click()
        return super(AccountPaymentRegister, self).action_create_payments()