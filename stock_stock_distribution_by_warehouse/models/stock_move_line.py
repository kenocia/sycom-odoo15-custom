# -*- coding: utf-8 -*-
import json

from odoo import models, fields, api, _

import logging
logger = logging.getLogger(__name__)

class StockMoveLine(models.Model):
    _inherit = 'stock.move.line'

    def get_stock_content(self, quants=None, name=None, is_child=False):

        if not quants:
            return None

        name = name or quants[0].location_id.name
        stock_real = sum(quants.mapped('quantity')) or 0.0
        stock_reserved = sum(quants.mapped('reserved_quantity')) or 0.0
        stock_disponible = stock_real - stock_reserved

        if not stock_disponible:
            return None

        values = {
            'name': name,
            'is_child': is_child,
            'stock_real': stock_real,
            'stock_reserved': stock_reserved,
            'stock_disponible': stock_disponible,
        }
        return values

    def _get_quants_by_location(self, location=None):
        domain = [
            ('location_id', 'child_of', location.id), 
            ('product_id', '=', self.product_id.id),
            ('location_id.special_location', '=', False)
        ]

        quants = self.env['stock.quant'].sudo().search(domain)
        return quants

    @api.depends('product_id')
    def _get_stock_distribution_info_JSON(self):
        for rec in self:
            if not rec.product_id:
                rec.stock_distribution_widget = json.dumps(False)
                return

            info = {
                'title': 'Stock Disponible por Almacen', 
                'outstanding': False, 
                'content': []
            }

            warehouses = self.env['stock.warehouse'].sudo().search([('company_id','=',self.env.company.id)])

            for wh in warehouses:
                wh_location_id = wh.lot_stock_id

                quants = rec._get_quants_by_location( wh_location_id.location_id )
                stock_values = rec.get_stock_content(quants, wh.name)

                if not stock_values:
                    continue

                info['content'].append( stock_values )

                # para las ubicaciones hijas
                for quant in quants:
                    stock_values = rec.get_stock_content( quant, quant.location_id.name, True )
                    if not stock_values:
                        continue
                    info['content'].append( stock_values )

            # logger.error('infoooo: %s', info)
            rec.stock_distribution_widget = json.dumps(info)


    stock_distribution_widget = fields.Text(compute='_get_stock_distribution_info_JSON', string="Stock Detallado")

