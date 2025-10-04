# -*- coding: utf-8 -*-
# Part of SysNeo. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api


class ResBranch(models.Model):
    _inherit = "res.branch"

    journal_ids = fields.One2many('account.journal', 'branch_id', string='Diarios')
    journals_count = fields.Integer(compute='_compute_journals_count', string='Cantidad Diarios')

    @api.depends('journal_ids')
    def _compute_journals_count(self):
        for rec in self:
            rec.journals_count = len(rec.journal_ids)
