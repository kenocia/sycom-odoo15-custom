from odoo import models, fields

class ResUsers(models.Model):
    _inherit = 'res.users'
    
    can_modify_product_price = fields.Boolean(string='Can Modify Product Prices')
