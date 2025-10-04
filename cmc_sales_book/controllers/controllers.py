# -*- coding: utf-8 -*-
# from odoo import http


# class CmcSarTaxes(http.Controller):
#     @http.route('/cmc_sar_taxes/cmc_sar_taxes', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/cmc_sar_taxes/cmc_sar_taxes/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('cmc_sar_taxes.listing', {
#             'root': '/cmc_sar_taxes/cmc_sar_taxes',
#             'objects': http.request.env['cmc_sar_taxes.cmc_sar_taxes'].search([]),
#         })

#     @http.route('/cmc_sar_taxes/cmc_sar_taxes/objects/<model("cmc_sar_taxes.cmc_sar_taxes"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('cmc_sar_taxes.object', {
#             'object': obj
#         })
