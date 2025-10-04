{
    'name': 'Numero de orden de entrega en Factura',
    'version': '1.0',
    'summary': 'Adds the first delivery order number to sale invoices',
    'sequence': 10,
    'description': """Añade el número de la orden de entrega en las facturas de venta.""",
    'category': 'Accounting',
    'author': 'TuNombre',
    'website': 'https://tuwebsite.com',
    'depends': ['base', 'sale', 'account'],
    'data': [
        'views/account_move_view.xml',
        #'reports/invoice_report.xml',
    ],
    'demo': [],
    'installable': True,
    'application': False,
    'auto_install': False,
}
