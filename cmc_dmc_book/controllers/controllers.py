# -*- coding: utf-8 -*-
# from odoo import http


# class CmcDmcBook(http.Controller):
#     @http.route('/cmc_dmc_book/cmc_dmc_book', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/cmc_dmc_book/cmc_dmc_book/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('cmc_dmc_book.listing', {
#             'root': '/cmc_dmc_book/cmc_dmc_book',
#             'objects': http.request.env['cmc_dmc_book.cmc_dmc_book'].search([]),
#         })

#     @http.route('/cmc_dmc_book/cmc_dmc_book/objects/<model("cmc_dmc_book.cmc_dmc_book"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('cmc_dmc_book.object', {
#             'object': obj
#         })
