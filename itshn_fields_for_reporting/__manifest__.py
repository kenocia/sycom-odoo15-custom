{
    'name': 'Campos para reportes',
    'version': '0.0.1.0',
    'category': 'Custom',
    'description': """Campos requeridos para mejora de datos produto utilizables en reportes""",
    'author': 'IT Solutions',
    'website': 'https://www.itechnologysol.com',
    'depends': ['base', 'product', 'sale', 'purchase', 'stock'],
    'data': [
        'views/product_template_view.xml',
    ],
    'installable': True,
    'auto_install': False,
    'application': True,
}