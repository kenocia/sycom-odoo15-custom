{
    'name': 'Número de Entrega en Factura',
    'version': '1.0',
    'category': 'Invoice',
    'summary': 'Añadir número de entrega en factura',
    'depends': ['base', 'sale', 'account'],
    'data': [
        'views/invoice_view.xml',
        #'views/report_invoice.xml',
    ],
    'installable': True,
    'auto_install': False,
}
