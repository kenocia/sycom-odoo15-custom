# -*- coding: utf-8 -*-
# Part of SysNeo. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api
from odoo.exceptions import UserError


class AccountJournal(models.Model):
    _inherit = 'account.journal'

    payment_type = fields.Selection([('cash', "Contado"),('credit', "Crédito")], string="Tipo de pago", default='cash')