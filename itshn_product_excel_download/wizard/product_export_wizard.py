from odoo import models, fields, _
import base64
import io
from PIL import Image
import xlsxwriter

class ProductExportWizard(models.TransientModel):
    _name = 'product.export.wizard'
    _description = 'Product Export Wizard'

    file_data = fields.Binary('Archivo')
    file_name = fields.Char('Nombre de archivo', default='product_export.xlsx')
    pricelist_id = fields.Many2one('product.pricelist', string='Lista de Precios')

    def export_products_to_excel(self):
        active_ids = self.env.context.get('active_ids', [])
        products = self.env['product.template'].browse(active_ids)

        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output, {'in_memory': True})
        worksheet = workbook.add_worksheet()

        # Set the headers with bold format
        bold_format = workbook.add_format({'bold': True})
        headers = [_('Imagen'), _('Nombre'), _('Referencia'), _('Cantidad a Mano'), _('Precio en producto'), _('Precio de Tarifa')]
        for col_num, header in enumerate(headers):
            worksheet.write(0, col_num, header, bold_format)

        row = 1
        image_col_width = 64  # Assuming image thumbnail width to adjust column width
        for product in products:
            if product.image_1920:
                image_data = io.BytesIO(base64.b64decode(product.image_1920))
                image = Image.open(image_data)
                image.thumbnail((image_col_width, image_col_width))
                image_data = io.BytesIO()
                image.save(image_data, format='PNG')
                worksheet.set_row(row, image_col_width)  # Set the row height to match the image
                worksheet.insert_image(row, 0, 'image.png', {'image_data': image_data, 'x_scale': 1, 'y_scale': 1})

            # Get the price from the specified pricelist
            pricelist_price = None
            if self.pricelist_id:
                product_context = dict(self.env.context, partner_id=self.env.user.partner_id.id, quantity=1, pricelist=self.pricelist_id.id)
                pricelist_price = self.pricelist_id.with_context(product_context)._compute_price_rule([(product, 1.0, self.env.user.partner_id)])[product.id][0]

            pricelist_price_display = '' if pricelist_price in [None, 0.0] else pricelist_price

            worksheet.write(row, 1, product.name)
            worksheet.write(row, 2, product.default_code)
            worksheet.write(row, 3, product.qty_available)
            worksheet.write(row, 4, product.list_price)
            worksheet.write(row, 5, pricelist_price_display)
            row += 1

        workbook.close()
        output.seek(0)
        file_data = base64.b64encode(output.read())

        self.write({
            'file_data': file_data,
            'file_name': self.file_name
        })

        return {
            'type': 'ir.actions.act_url',
            'url': 'web/content/?model=product.export.wizard&id={}&field=file_data&filename_field=file_name&download=true'.format(self.id),
            'target': 'new',
        }
