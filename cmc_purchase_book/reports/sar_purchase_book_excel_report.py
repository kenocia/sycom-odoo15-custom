from odoo import models
from datetime import datetime
import base64
import io


class SarExcelPurchaseBook(models.TransientModel):
    _name = 'report.cmc_purchase_book.purchase_book_excel_report'
    _inherit = 'report.report_xlsx.abstract'

    def generate_xlsx_report(self, workbook, data, books):

        # -----------------------------------STYLES--------------------------------------
        main_tittle_style = workbook.add_format({
            'bold': True,
            'align': 'center',
            'border': 1,
        })

        title_style = workbook.add_format({
            'bold': True,
        })

        thead_style = workbook.add_format({
            'bold': True,
            'border': 1,
            'bg_color': '#F3F781',
            'align': 'center',
        })

        date_style = workbook.add_format({
            'align': 'right',
        })

        number_styles = workbook.add_format({
            'align': 'right',
        })

        footer_numbers_style = workbook.add_format({
            'align': 'right',
            'bold': True,
        })

        # -------------------------------- REPORT ----------------------------

        for book in books:
            # Creando la Hoja de Excel
            sheet = workbook.add_worksheet(book.name)

            # -------------------------SETTING COLUMN WIDTHS:-----------------------------
            sheet.set_column('B:B', 17)
            sheet.set_column('C:C', 60)
            sheet.set_column('D:G', 22)
            sheet.set_column('H:L', 18)

            # --------------------------REPORT GENERAL DATA--------------------------------
            sheet.merge_range(1, 1, 1, 11, self.env.company.name.upper(), main_tittle_style)
            sheet.write(3, 1, 'Libro de Compras', title_style)
            sheet.merge_range(4, 1, 4, 2, 'EXPRESADAS EN LEMPIRAS DE HONDURAS', title_style)

            if self.env.company.logo:
                company_logo = io.BytesIO(base64.b64decode(self.env.company.logo))
                sheet.insert_image(3, 9, 'image.png', {'image_data': company_logo,
                                                        'x_scale': 0.70,
                                                        'y_scale': 0.70})

            sheet.write(6, 1, 'Fecha de Inicio', title_style)
            sheet.write(6, 2, book.date_from.strftime("%d/%m/%Y"))
            sheet.write(7, 1, 'Total Compras', title_style)
            sheet.write(7, 2, 'L {:,.2f}'.format(book.total_purchases))
            sheet.write(8, 1, 'Compras Gravadas', title_style)
            sheet.write(8, 2, 'L {:,.2f}'.format(book.taxed_total_amount))

            sheet.write(6, 3, 'Fecha de Inicio', title_style)
            sheet.write(6, 5, book.date_to.strftime("%d/%m/%Y"))
            sheet.write(7, 3, 'Compras Exentas', title_style)
            sheet.write(7, 5, 'L {:,.2f}'.format(book.total_exempt_amount))
            sheet.write(8, 3, 'Compras Exoneradas', title_style)
            sheet.write(8, 5, 'L {:,.2f}'.format(book.total_exonerated_amount))
            sheet.write(9, 3, 'Total Impuestos', title_style)
            sheet.write(9, 5, 'L {:,.2f}'.format(book.tax_total))

            # --------------------TABLE HEAD------------------------------
            sheet.write(11, 1, 'Fecha', thead_style)
            sheet.write(11, 2, 'Proveedor', thead_style)
            sheet.write(11, 3, 'RTN', thead_style)
            sheet.write(11, 4, 'CAI', thead_style)
            sheet.write(11, 5, '# Factura', thead_style)
            sheet.write(11, 6, 'Total Gravado', thead_style)
            sheet.write(11, 7, 'Total Exento', thead_style)
            sheet.write(11, 8, 'Total Exonerado', thead_style)
            sheet.write(11, 9, 'Impuestos', thead_style)
            sheet.write(11, 10, 'Subtotal', thead_style)
            sheet.write(11, 11, 'Total', thead_style)

            # --------------------REPORT LINES ---------------------------
            row_start = 12
            col_start = 1
            for book_line in book.line_ids:
                sheet.write(row_start, col_start, book_line.date.strftime("%d/%m/%Y"))
                col_start += 1
                sheet.write(row_start, col_start, book_line.provider_id.name)
                col_start += 1
                if book_line.provider_id.vat: sheet.write(row_start, col_start, book_line.provider_id.vat)
                col_start += 1
                if book_line.cai: sheet.write(row_start, col_start, book_line.cai)
                col_start += 1
                if book_line.invoice_number: sheet.write(row_start, col_start, book_line.invoice_number)
                col_start += 1
                sheet.write(row_start, col_start, '{:,.2f}'.format(book_line.taxed_total_amount), number_styles)
                col_start += 1
                sheet.write(row_start, col_start, '{:,.2f}'.format(book_line.total_exempt_amount), number_styles)
                col_start += 1
                sheet.write(row_start, col_start, '{:,.2f}'.format(book_line.total_exonerated_amount), number_styles)
                col_start += 1
                sheet.write(row_start, col_start, '{:,.2f}'.format(book_line.tax_total), number_styles)
                col_start += 1
                sheet.write(row_start, col_start, '{:,.2f}'.format(book_line.subtotal), number_styles)
                col_start += 1
                sheet.write(row_start, col_start, '{:,.2f}'.format(book_line.total), number_styles)

                # Reiniciando la vuelta
                row_start += 1
                col_start = 1

            # -------------------------------TOTALS------------------------------
            sheet.write(row_start, 6, '{:,.2f}'.format(book.taxed_total_amount), footer_numbers_style)
            sheet.write(row_start, 7, '{:,.2f}'.format(book.total_exempt_amount), footer_numbers_style)
            sheet.write(row_start, 8, '{:,.2f}'.format(book.total_exonerated_amount), footer_numbers_style)
            sheet.write(row_start, 9, '{:,.2f}'.format(book.tax_total), footer_numbers_style)
            sheet.write(row_start, 10, '{:,.2f}'.format(book.subtotal_purchases), footer_numbers_style)
            sheet.write(row_start, 11, '{:,.2f}'.format(book.total_purchases), footer_numbers_style)
