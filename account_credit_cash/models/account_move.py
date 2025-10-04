# -*- coding: utf-8 -*-
# Part of SysNeo. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api
from odoo.exceptions import UserError


class AccountMove(models.Model):
    _inherit = 'account.move'
    
    def _get_journal_credit_cash(self, payment_type):
        payment_type = payment_type or self.partner_id.payment_type 
        journal_type = self.journal_id.type
        journal = None
        
        company_id = self._context.get('default_company_id', self.env.company.id)
        
        domain = [
            ('company_id', '=', company_id), 
            ('type', '=', journal_type), 
        ]
        if payment_type:
            domain += [('payment_type', '=', payment_type)]
            
        domain_store = [('branch_id', '=', self.branch_id.id)]
        currency_domain = [('currency_id', '=', self.currency_id.id)]
        
        journal = self.env['account.journal'].search(domain + domain_store + currency_domain, limit=1)
        
        if not journal:
            journal = self.env['account.journal'].search(domain + domain_store, limit=1)
            
        if not journal:
            journal = self.env['account.journal'].search(domain, limit=1)
            
        return journal
    
    def get_payment_type(self):
        payment_type = self.partner_id.payment_type
        if payment_type == 'credit':
            payment_type = self.invoice_payment_term_id.payment_type or payment_type
        return payment_type
    
    @api.onchange('invoice_payment_term_id')
    def _onchange_invoice_payment_term_id(self):
        payment_type = self.get_payment_type()
        self.journal_id = self._get_journal_credit_cash(payment_type) or self.journal_id
    
    @api.onchange('partner_id')
    def _onchange_partner_id(self):
        res = super()._onchange_partner_id()
        payment_type = self.get_payment_type()
        self.journal_id = self._get_journal_credit_cash(payment_type) or self.journal_id
        return res
        
    def check_payment_type(self):
        if self.move_type not in ['out_invoice', 'out_refund']:
            return
        
        partner_payment_type = self.partner_id.payment_type
        
        if partner_payment_type == 'credit':
            return
        
        if partner_payment_type != self.journal_id.payment_type:
            raise UserError("No se puede validar la factura. Los tipos de pago son diferentes: Cliente(%s), Diario(%s)"%(self.partner_id.payment_type, self.journal_id.payment_type))
        
    def action_post(self):
        res = super().action_post()
        self.check_payment_type()
        return res