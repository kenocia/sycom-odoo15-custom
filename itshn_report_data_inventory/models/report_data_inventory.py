from odoo import models, fields, api

class ProductTemplate(models.Model):
    _inherit = 'product.template'

    precio_estandar = fields.Float(string='Precio Estándar', readonly=True, compute='_compute_custom_fields', store=True)
    nombre_categoria = fields.Char(string='Nombre de Categoría', readonly=True, compute='_compute_custom_fields', store=True)
    referencia_interna = fields.Char(string='Referencia Interna', readonly=True, compute='_compute_custom_fields', store=True)

    @api.depends('standard_price', 'categ_id', 'default_code')
    def _compute_custom_fields(self):
        for record in self:
            record.precio_estandar = record.standard_price
            record.nombre_categoria = record.categ_id.name if record.categ_id else ''
            record.referencia_interna = record.default_code

    def write(self, vals):
        # Llamar al método super para actualizar el producto
        result = super(ProductTemplate, self).write(vals)
        # No llamamos a _compute_custom_fields aquí porque Odoo ya lo gestionará
        return result

    @api.model
    def create(self, vals):
        # Llamar al método super para crear el producto
        product = super(ProductTemplate, self).create(vals)
        # Los campos se computarán automáticamente después de la creación
        return product

    @api.model
    def _update_custom_fields(self):
        # Método para actualizar los campos personalizados de todos los productos
        products = self.search([])
        products._compute_custom_fields()

    @api.model
    def init(self):
        # Inicializar los campos personalizados al instalar el módulo
        self._update_custom_fields()
