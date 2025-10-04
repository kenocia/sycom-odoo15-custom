# -*- coding: utf-8 -*-
# from odoo import http


# class EntregaFactura(http.Controller):
#     @http.route('/entrega_factura/entrega_factura', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/entrega_factura/entrega_factura/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('entrega_factura.listing', {
#             'root': '/entrega_factura/entrega_factura',
#             'objects': http.request.env['entrega_factura.entrega_factura'].search([]),
#         })

#     @http.route('/entrega_factura/entrega_factura/objects/<model("entrega_factura.entrega_factura"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('entrega_factura.object', {
#             'object': obj
#         })
