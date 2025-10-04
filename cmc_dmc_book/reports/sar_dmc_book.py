from odoo import models

class SarExcelPurchaseBook(models.TransientModel):
    _name = 'report.cmc_dmc_book.dmc_book_excel_report'
    _inherit = 'report.report_xlsx.abstract'

    def generate_xlsx_report(self, workbook, data, books):

        # -----------------------------------STYLES--------------------------------------
        main_tittle_style = workbook.add_format({
            'bold': True,
            'align': 'center',
            'bg_color': '#BEBEBE',
            'border': 1,
        })

        title_style = workbook.add_format({
            'bold': True,
        })

        thead_style = workbook.add_format({
            'bold': True,
            'align': 'center',
            'bg_color': '#BEBEBE',
            'border': 1,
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
            # Creando la Hoja 1 del Excel
            sheet1 = workbook.add_worksheet('Detalle Compras')

            # --------------------------- Seteando los anchos de las columnas ----------------------------
            # Nota Mental, ir escalando de 20 en 20
            sheet1.set_column('A:A', 25)
            sheet1.set_column('B:B', 50)
            sheet1.set_column('C:C', 25)
            sheet1.set_column('D:D', 40)
            sheet1.set_column('E:F', 18)
            sheet1.set_column('G:G', 22)
            sheet1.set_column('H:J', 18)
            sheet1.set_column('K:K', 40)
            sheet1.set_column('L:L', 20)
            sheet1.set_column('M:N', 25)
            sheet1.set_column('O:P', 20)

            # --------------------------- Encabezados y Agrupaciones -------------------------------------
            sheet1.merge_range(0, 0, 0, 2, 'HOJA EXCEL No.1 DETALLE COMPRAS LOCALES', main_tittle_style)

            sheet1.merge_range(1, 4, 1, 7, 'NÚMERO DE DOCUMENTO FISCAL', main_tittle_style)
            sheet1.merge_range(1, 8, 1, 10, 'ÓRDENES DE COMPRA EXCENTA (OCE)', main_tittle_style)
            sheet1.merge_range(1, 11, 1, 13, 'SUB TOTAL DE COMPRAS', main_tittle_style)
            sheet1.merge_range(1, 14, 1, 15, 'CRÉDITO FISCAL ISV', main_tittle_style)


            # ---------------------------- Cabeceras de la tablas del excel --------------------------------
            thead_col = 0

            sheet1.write(2, thead_col, 'R.T.N. DEL PROVEEDOR', thead_style)
            thead_col += 1
            sheet1.write(2, thead_col, 'NOMBRES APELLIDOS O RAZÓN SOCIAL DEL PROVEEDOR', thead_style)
            thead_col += 1
            sheet1.write(2, thead_col, 'FECHA DD/MM/AAAA', thead_style)
            thead_col += 1
            sheet1.write(2, thead_col, 'CAI', thead_style)
            thead_col += 1
            sheet1.write(2, thead_col, 'ESTABLECIMIENTO', thead_style)
            thead_col += 1
            sheet1.write(2, thead_col, 'PUNTO DE EMISIÓN', thead_style)
            thead_col += 1
            sheet1.write(2, thead_col, 'TIPO DE DOCUMENTO', thead_style)
            thead_col += 1
            sheet1.write(2, thead_col, 'CORRELATIVO', thead_style)
            thead_col += 1
            sheet1.write(2, thead_col, 'COMPRA CON OCE', thead_style)
            thead_col += 1
            sheet1.write(2, thead_col, 'No. RESOLUCIÓN', thead_style)
            thead_col += 1
            sheet1.write(2, thead_col, 'FECHA DE LA RESOLUCIÓN DD/MM/AAAA', thead_style)
            thead_col += 1
            sheet1.write(2, thead_col, 'IMPORTE EXENTO', thead_style)
            thead_col += 1
            sheet1.write(2, thead_col, 'IMPORTE GRAVADO 15%', thead_style)
            thead_col += 1
            sheet1.write(2, thead_col, 'IMPORTE GRAVADO 18%', thead_style)
            thead_col += 1
            sheet1.write(2, thead_col, 'IMPUESTO 15%', thead_style)
            thead_col += 1
            sheet1.write(2, thead_col, 'IMPUESTO 18%', thead_style)

            # ---------------------------- Líneas de la tabla del excel --------------------------------
            row_start = 3
            col_start = 0
            for book_line in book.line_ids:
                if not book_line.journal_id.import_journal_dmc_book:

                    if book_line.provider_rtn:
                        sheet1.write(row_start, col_start, book_line.provider_rtn)
                    col_start += 1

                    sheet1.write(row_start, col_start, book_line.provider_id.name)
                    col_start += 1

                    sheet1.write(row_start, col_start, book_line.date.strftime("%d/%m/%Y"))
                    col_start += 1

                    if book_line.cai:
                        sheet1.write(row_start, col_start, book_line.cai)
                    col_start += 1

                    if book_line.establishment:
                        sheet1.write(row_start, col_start, book_line.establishment)
                    col_start += 1

                    if book_line.emission_point:
                        sheet1.write(row_start, col_start, book_line.emission_point)
                    col_start += 1

                    if book_line.document_type:
                        sheet1.write(row_start, col_start, book_line.document_type)
                    col_start += 1

                    if book_line.invoice_number:
                        sheet1.write(row_start, col_start, book_line.invoice_number)
                    col_start += 1

                    if book_line.oc_purchase:
                        sheet1.write(row_start, col_start, book_line.oc_purchase)
                    col_start += 1

                    if book_line.n_resolution:
                        sheet1.write(row_start, col_start, book_line.n_resolution)
                    col_start += 1

                    if book_line.resolution_date:
                        sheet1.write(row_start, col_start, book_line.resolution_date.strftime("%d/%m/%Y"))
                    col_start += 1

                    sheet1.write(row_start, col_start, '{:,.2f}'.format(book_line.total_exempt_amount), number_styles)
                    col_start += 1

                    sheet1.write(row_start, col_start, '{:,.2f}'.format(book_line.taxed_total_15), number_styles)
                    col_start += 1

                    sheet1.write(row_start, col_start, '{:,.2f}'.format(book_line.taxed_total_18), number_styles)
                    col_start += 1

                    sheet1.write(row_start, col_start, '{:,.2f}'.format(book_line.tax_15), number_styles)
                    col_start += 1

                    sheet1.write(row_start, col_start, '{:,.2f}'.format(book_line.tax_18), number_styles)
                    col_start += 1

                    # Reiniciando la vuelta
                    row_start += 1
                    col_start = 0

                totals_col_start = 11
                # -------------------------------TOTALS------------------------------
                sheet1.write(row_start, totals_col_start, '{:,.2f}'.format(book.total_exempt_amount), footer_numbers_style)
                totals_col_start += 1
                sheet1.write(row_start, totals_col_start, '{:,.2f}'.format(book.taxed_total_15), footer_numbers_style)
                totals_col_start += 1
                sheet1.write(row_start, totals_col_start, '{:,.2f}'.format(book.taxed_total_18), footer_numbers_style)
                totals_col_start += 1
                sheet1.write(row_start, totals_col_start, '{:,.2f}'.format(book.tax_15_amount), footer_numbers_style)
                totals_col_start += 1
                sheet1.write(row_start, totals_col_start, '{:,.2f}'.format(book.tax_18_amount), footer_numbers_style)

            # ----------------------------------HOJA 2 DEL EXCEL --------------------------------------
            sheet2 = workbook.add_worksheet('Detalle Importaciones')

            # --------------------------- Seteando los anchos de las columnas ----------------------------
            sheet2.set_column('A:A', 50)
            sheet2.set_column('B:B', 65)
            sheet2.set_column('C:C', 25)
            sheet2.set_column('D:D', 35)
            sheet2.set_column('E:F', 65)

            # --------------------------- Encabezados y Agrupaciones -------------------------------------
            sheet2.merge_range(0, 0, 0, 2, 'HOJA EXCEL No. 4 DETALLE IMPORTACIONES', main_tittle_style)

            # ---------------------------- Cabeceras de la tablas del excel --------------------------------
            thead_col = 0

            sheet2.write(2, thead_col, 'IDENTIFICADOR TRIBUTARIO DEL PROVEEDOR ', thead_style)
            thead_col += 1
            sheet2.write(2, thead_col, 'NOMBRES APELLIDOS O RAZÓN SOCIAL DEL PROVEEDOR', thead_style)
            thead_col += 1
            sheet2.write(2, thead_col, 'NÚMERO DE LA DUA', thead_style)
            thead_col += 1
            sheet2.write(2, thead_col, 'NÚMERO DE LA LIQUIDACIÓN', thead_style)
            thead_col += 1
            sheet2.write(2, thead_col, 'NÚMERO DE LA RESOLUCIÓN DE EXONERACIÓN (SEFIN)', thead_style)
            thead_col += 1
            sheet2.write(2, thead_col, 'FECHA DE VENCIMIENTO DE LA RESOLUCIÓN DD/MM/AAAA', thead_style)

            # ---------------------------- Líneas de la tabla del excel --------------------------------
            row_start = 3
            col_start = 0
            for book_line in book.line_ids:
                if book_line.journal_id.import_journal_dmc_book:

                    if book_line.provider_rtn:
                        sheet2.write(row_start, col_start, book_line.provider_rtn)
                    col_start += 1

                    sheet2.write(row_start, col_start, book_line.provider_id.name)
                    col_start += 1

                    if book_line.dua_number:
                        sheet2.write(row_start, col_start, book_line.dua_number)
                    col_start += 1

                    if book_line.n_boletin:
                        sheet2.write(row_start, col_start, book_line.n_boletin)
                    col_start += 1

                    # Reiniciando la vuelta
                    row_start += 1
                    col_start = 0

