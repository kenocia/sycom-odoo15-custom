# -*- encoding: utf-8 -*-
from odoo import api, fields, models

class HnAccountMoveInherit(models.Model):
    _inherit = 'account.move'

    #Campos nuevos Libros de Venta
    exclude_from_sales_books = fields.Boolean(string='Excluir de los libros de ventas',
                                                 help="Si marca esta casilla, este movimiento no será tomado en cuenta para los libros de ventas")