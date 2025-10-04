# -*- coding: utf-8 -*-
# Part of SysNeo. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api
from odoo.exceptions import AccessError, UserError, ValidationError

class AccountCloseBox(models.Model):
    _inherit = 'account.close.box'
    
    @api.model
    def default_get(self, default_fields):
        res = super(AccountCloseBox, self).default_get(default_fields)
        branch_id = False

        if self._context.get('branch_id'):
            branch_id = self._context.get('branch_id')
        elif self.env.user.branch_id:
            branch_id = self.env.user.branch_id.id
        res.update({
            'branch_id' : branch_id
        })
        return res
    
    branch_id = fields.Many2one('res.branch', string='Rama')