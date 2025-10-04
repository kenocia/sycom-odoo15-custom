# -*- coding: utf-8 -*-
# Part of SysNeo. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api
from odoo.exceptions import UserError


class AccountJournal(models.Model):
    _inherit = 'account.journal'

    is_transfer = fields.Boolean(string="Es Transferencia")
    is_click_purchase = fields.Boolean(string="Es Compra Click")