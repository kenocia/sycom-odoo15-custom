from odoo import models
from datetime import datetime
import base64
import io


class SarExcelSalesBook(models.TransientModel):
    _name = 'report.cmc_sales_book.sales_book_excel_report'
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

        center_style = workbook.add_format({
            'align': 'center',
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
            sheet.set_column('D:D', 22)
            sheet.set_column('E:E', 40)
            sheet.set_column('F:H', 22)
            sheet.set_column('I:N', 18)

            # --------------------------REPORT GENERAL DATA--------------------------------
            sheet.merge_range(1, 1, 1, 14, self.env.company.name.upper(), main_tittle_style)
            sheet.write(3, 1, 'Libro de Ventas', title_style)
            sheet.merge_range(4, 1, 4, 2, 'EXPRESADAS EN LEMPIRAS DE HONDURAS', title_style)

            if self.env.company.logo:
                company_logo = io.BytesIO(base64.b64decode(self.env.company.logo))
                sheet.insert_image(3, 10, 'image.png', {'image_data': company_logo,
                                                        'x_scale': 0.15,
                                                        'y_scale': 0.15})

            sheet.write(6, 1, 'Fecha de Inicio', title_style)
            sheet.write(6, 2, book.date_from.strftime("%d/%m/%Y"))
            sheet.write(7, 1, 'Total Ventas', title_style)
            sheet.write(7, 2, 'L {:,.2f}'.format(book.total_sales))
            sheet.write(8, 1, 'Ventas Gravadas', title_style)
            sheet.write(8, 2, 'L {:,.2f}'.format(book.taxed_total_amount))

            sheet.write(6, 3, 'Fecha de Inicio', title_style)
            sheet.write(6, 5, book.date_to.strftime("%d/%m/%Y"))
            sheet.write(7, 3, 'Ventas Exentas', title_style)
            sheet.write(7, 5, 'L {:,.2f}'.format(book.total_exempt_amount))
            sheet.write(8, 3, 'Ventas Exoneradas', title_style)
            sheet.write(8, 5, 'L {:,.2f}'.format(book.total_exonerated_amount))
            sheet.write(9, 3, 'Total Impuestos', title_style)
            sheet.write(9, 5, 'L {:,.2f}'.format(book.tax_total))

            # --------------------TABLE HEAD------------------------------
            sheet.write(11, 1, 'Fecha', thead_style)
            sheet.write(11, 2, 'Cliente', thead_style)
            sheet.write(11, 3, 'RTN', thead_style)
            sheet.write(11, 4, 'CAI', thead_style)
            sheet.write(11, 5, '# Factura', thead_style)
            sheet.write(11, 6, 'No de Orden de Compra', thead_style)
            sheet.write(11, 7, 'Orden de compra exenta', thead_style)
            sheet.write(11, 8, 'Total Gravado', thead_style)
            sheet.write(11, 9, 'Total Exento', thead_style)
            sheet.write(11, 10, 'Total Exonerado', thead_style)
            sheet.write(11, 11, 'Subtotal', thead_style)
            sheet.write(11, 12, 'Impuestos', thead_style)
            sheet.write(11, 13, 'Total', thead_style)
            sheet.write(11, 14, 'Tipo', thead_style)

            # --------------------REPORT LINES ---------------------------
            row_start = 12
            col_start = 1
            for book_line in book.line_ids:
                sheet.write(row_start, col_start, book_line.date.strftime("%d/%m/%Y"))
                col_start += 1
                sheet.write(row_start, col_start, book_line.partner_id.name)
                col_start += 1
                if book_line.partner_id.vat: sheet.write(row_start, col_start, book_line.partner_id.vat)
                col_start += 1
                if book_line.cai: sheet.write(row_start, col_start, book_line.cai)
                col_start += 1
                if book_line.invoice_number: sheet.write(row_start, col_start, book_line.invoice_number)
                col_start += 1
                if book_line.n_oce: sheet.write(row_start, col_start, book_line.n_oce)
                col_start += 1
                if book_line.oce: sheet.write(row_start, col_start, book_line.oce)
                col_start += 1
                sheet.write(row_start, col_start, '{:,.2f}'.format(book_line.taxed_total_amount), number_styles)
                col_start += 1
                sheet.write(row_start, col_start, '{:,.2f}'.format(book_line.total_exempt_amount), number_styles)
                col_start += 1
                sheet.write(row_start, col_start, '{:,.2f}'.format(book_line.total_exonerated_amount), number_styles)
                col_start += 1
                sheet.write(row_start, col_start, '{:,.2f}'.format(book_line.subtotal), number_styles)
                col_start += 1
                sheet.write(row_start, col_start, '{:,.2f}'.format(book_line.tax_total), number_styles)
                col_start += 1
                sheet.write(row_start, col_start, '{:,.2f}'.format(book_line.total), number_styles)
                col_start += 1
                if book_line.tax_total > 0 and book_line.total_exempt_amount == 0:
                    sheet.write(row_start, col_start, 'Gravada', center_style)
                elif book_line.total_exempt_amount > 0 and book_line.tax_total == 0:
                    sheet.write(row_start, col_start, 'Exenta', center_style)
                elif book_line.tax_total > 0 and book_line.total_exempt_amount > 0:
                    sheet.write(row_start, col_start, 'Gravada/Exenta', center_style)
                elif book_line.total_exonerated_amount > 0:
                    sheet.write(row_start, col_start, 'Exonerada', center_style)


                # Reiniciando la vuelta
                row_start += 1
                col_start = 1

            # -------------------------------TOTALS------------------------------
            sheet.write(row_start, 8, '{:,.2f}'.format(book.taxed_total_amount), footer_numbers_style)
            sheet.write(row_start, 9, '{:,.2f}'.format(book.total_exempt_amount), footer_numbers_style)
            sheet.write(row_start, 10, '{:,.2f}'.format(book.total_exonerated_amount), footer_numbers_style)
            sheet.write(row_start, 11, '{:,.2f}'.format(book.subtotal_sales), footer_numbers_style)
            sheet.write(row_start, 12, '{:,.2f}'.format(book.tax_total), footer_numbers_style)
            sheet.write(row_start, 13, '{:,.2f}'.format(book.total_sales), footer_numbers_style)
