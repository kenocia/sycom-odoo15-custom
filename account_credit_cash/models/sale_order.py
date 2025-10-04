# -*- coding: utf-8 -*-
# Part of SysNeo. See LICENSE file for full copyright and licensing details.

from odoo import _, api, exceptions, fields, models
from odoo.exceptions import UserError, ValidationError

import logging
_logger = logging.getLogger(__name__)

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    def _get_journal_credit_cash(self, payment_type):
        payment_type = payment_type or self.partner_id.payment_type 
        journal_type = 'sale'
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
            
        return journal.id

    def get_journal_client(self):
        journal_id = False
        payment_type = self.partner_id.payment_type

        if not payment_type:
            return journal_id

        if payment_type == 'credit':
            payment_type = self.payment_term_id.payment_type or payment_type
            
        # _logger.error("payment_type %s", payment_type)

        return self._get_journal_credit_cash(payment_type)
    
    def _prepare_invoice(self):
        invoice_vals = super()._prepare_invoice()
        invoice_vals['journal_id'] = self.get_journal_client() or invoice_vals['journal_id']
        return invoice_vals
