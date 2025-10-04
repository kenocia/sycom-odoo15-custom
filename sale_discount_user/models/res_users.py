# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class Users(models.Model):
    _inherit = "res.users"
    
    discount_max = fields.Float(string="Desc. Máximo %", digits='Discount', default=0.0)