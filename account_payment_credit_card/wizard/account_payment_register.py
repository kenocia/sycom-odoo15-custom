# -*- coding: utf-8 -*-
# Part of SysNeo. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api, _
from odoo.exceptions import UserError

class AccountPaymentRegister(models.TransientModel):
    _inherit = 'account.payment.register'
    
    info_credit_card = fields.Char(string="Info. T.Crédito", size=4)
    is_credit_card = fields.Boolean(string="Es Tarjeta de Crédito", related='journal_id.is_credit_card')
    
    def _create_payment_vals_from_batch(self, batch_result):
        payment_vals = super(AccountPaymentRegister, self)._create_payment_vals_from_batch(batch_result)
        payment_vals['info_credit_card'] = self.info_credit_card
        return payment_vals
    
    def _create_payment_vals_from_wizard(self):
        payment_vals = super(AccountPaymentRegister, self)._create_payment_vals_from_wizard()
        payment_vals['info_credit_card'] = self.info_credit_card
        return payment_vals
    
    def validate_credit_card_payment(self):
        if not self.is_credit_card:
            return
        if not self.info_credit_card:
            raise UserError("Usted debe ingresar la información de la tarjeta de crédito (4 dígitos)")
        if len(self.info_credit_card) < 4:
            raise UserError("La información de la tarjeta de crédito debe ser de 4 dígitos")
    
    def action_create_payments(self):
        self.validate_credit_card_payment()
        return super(AccountPaymentRegister, self).action_create_payments()