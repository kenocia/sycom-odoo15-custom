# -*- coding: utf-8 -*-
# Part of SysNeo. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api
from odoo.exceptions import UserError

class AccountPayment(models.Model):
    _inherit = 'account.payment'
    
    info_credit_card = fields.Char(string="Info. T.Crédito", size=4)
    is_credit_card = fields.Boolean(string="Es Tarjeta de Crédito", related='journal_id.is_credit_card')