{
    'name': 'ITSHN Product Excel Download',
    'version': '1.0',
    'category': 'Product',
    'summary': 'Download selected products data in Excel format',
    'author': 'Your Name',
    'depends': ['base', 'product', 'stock'],
    'data': [
        'security/ir.model.access.csv',
        'wizard/product_export_wizard_view.xml',
        'views/product_template_view.xml',
    ],
    'installable': True,
    'application': False,
}
