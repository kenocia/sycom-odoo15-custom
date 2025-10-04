from odoo import fields, models, tools


class AccountReportSar(models.Model):
    _name = 'account.report.sar'
    _description = 'Reporte de libros contables SAR'
    _auto = False

    fecha = fields.Date(readonly=True)
    empresa = fields.Char(readonly=True)
    sucursal = fields.Char(readonly=True)
    branch_ids = fields.Integer(readonly=True)
    rtn = fields.Char(readonly=True)
    state = fields.Selection([
        ('draft', 'Unposted'), ('posted', 'Posted'), ('cancel', 'Cancelled')], 'Status', readonly=True)
    factura = fields.Char(readonly=True)

    no_tax_def = fields.Monetary(readonly=True, string='Sin Ind. Impuesto', currency_field='company_currency_id')
    isvimp = fields.Monetary(readonly=True, string='isvimp', currency_field='company_currency_id')
    exeimp = fields.Monetary(readonly=True, string='', currency_field='company_currency_id')
    isvr10 = fields.Monetary(readonly=True, string='', currency_field='company_currency_id')
    exento = fields.Monetary(readonly=True, string='Importe Exento', currency_field='company_currency_id')
    exonerado = fields.Monetary(readonly=True, string='Importe Exonerado', currency_field='company_currency_id')
    gravado = fields.Monetary(readonly=True, currency_field='company_currency_id')
    gravado15 = fields.Monetary(readonly=True, string='Gravado 15%', currency_field='company_currency_id')
    gravado18 = fields.Monetary(readonly=True, string='Gravado 18%', currency_field='company_currency_id')
    impuesto15 = fields.Monetary(readonly=True, string='Impuesto 15%', currency_field='company_currency_id')
    impuesto18 = fields.Monetary(readonly=True, string='Impuesto 18%', currency_field='company_currency_id')
    impuesto = fields.Monetary(readonly=True, string='Impuesto Total', currency_field='company_currency_id')
    total = fields.Monetary(readonly=True, currency_field='company_currency_id')
    type = fields.Char(readonly=True)
    journal_id = fields.Many2one('account.journal', readonly=True, auto_join=True)
    company_id = fields.Many2one('res.company', readonly=True, auto_join=True)
    company_currency_id = fields.Many2one(related='company_id.currency_id', readonly=True)
    move_id = fields.Many2one('account.move', string='Entry', auto_join=True)

    def init(self):
        cr = self._cr
        tools.drop_view_if_exists(cr, self._table)
        query = """select A.id,
                A.id as move_id,
                A.type,
                A.fecha,
                A.factura,
                A.state,
                A.journal_id,
                A.company_id,
                A.currency_id,
                A.empresa,
                A.sucursal,
                A.branch_ids,
                A.rtn,
                case when A.state != 'cancel' then coalesce(A.exento,0) else 0.00 end as exento,
                case when A.state != 'cancel' then coalesce(A.exonerado,0) else 0.00 end as exonerado,
                case when A.state != 'cancel' then coalesce(A.gravado,0) else 0.00 end as gravado,
                case when A.state != 'cancel' then coalesce(A.gravado15,0) else 0.00 end as gravado15,
                case when A.state != 'cancel' then coalesce(A.gravado18,0) else 0.00 end as gravado18,
                case when A.state != 'cancel' then coalesce(A.isv15,0) else 0.00 end as impuesto15,
                case when A.state != 'cancel' then coalesce(A.isv18,0) else 0.00 end as impuesto18,
                0 as no_tax_def,
                case when A.state != 'cancel' then coalesce(A.isvimp,0) else 0.00 end as isvimp,
                case when A.state != 'cancel' then coalesce(A.exeimp,0) else 0.00 end as exeimp,
                case when A.state != 'cancel' then coalesce(A.exexport,0) else 0.00 end as exexport,
                0 as isvr10,
                0 as impuesto,
                case when A.state != 'cancel' then A.montototal else 0.00 end as total
            from
            (select 
            t1.id,
            t1.type ,
            t1.fecha,
            t1.factura,
            t1.state ,
            t1.journal_id,
            t1.company_id,
            t1.currency_id,
            t1.empresa,
            t1.branch_ids,
            t1.sucursal,
            t1.rtn,
            case when t1.state ='cancel' then 0
            else
            case when t1.type = 'out_refund' then
            t1.exento *(-1)
            else
            t1.exento end end as exento, 
            case when t1.state ='cancel' then 0
            else
            case when t1.type = 'out_refund' then
            (t1.Gravado15ISV - t1.Gravado15)*(-1)
            else
            (t1.Gravado15ISV - t1.Gravado15) end end as isv15,
            case when t1.state ='cancel' then 0
            else
            case when t1.type = 'out_refund' then
            (t1.Gravado18ISV - t1.Gravado18)*(-1)
            else
            t1.Gravado18ISV - t1.Gravado18 end end as isv18,
            case when t1.state ='cancel' then 0
            else
            case when t1.type = 'out_refund' then
            (t1.isvimportacion)*(-1)
            else
            t1.isvimportacion end end as isvimp,
            case when t1.state ='cancel' then 0
            else
            case when t1.type = 'out_refund' then
            (t1.exeimportacion)*(-1)
            else 
            case when t1.moneda_id = 2
            then (t1.exeimportacion / t1.moneda)
            else
            t1.exeimportacion end end end as exeimp,
            case when t1.state ='cancel' then 0
            else
            case when t1.type = 'out_refund' then
            (t1.exexportaciones)*(-1)
            else 
            case when t1.moneda_id = 2
            then (t1.exexportaciones / t1.moneda)
            else
            t1.exexportaciones end end end as exexport,
            case when t1.state ='cancel' then 0
            else
            case when t1.type = 'out_refund' then
            (t1.Gravado15 + t1.Gravado18)*(-1)
            else
            t1.Gravado15 + t1.Gravado18 end end as gravado,
            case when t1.state ='cancel' then 0
            else
            case when t1.type = 'out_refund' then
            (t1.Gravado15)*(-1)
            else
            t1.Gravado15 end end as gravado15,
            case when t1.state ='cancel' then 0
            else
            case when t1.type = 'out_refund' then
            (t1.Gravado18)*(-1)
            else
            t1.Gravado18 end end as gravado18,
            case when t1.state ='cancel' then 0
            else
            case when t1.type = 'out_refund' then
            (t1.exonerado)*(-1)
            else
            t1.exonerado end end as exonerado,
            case when t1.state ='cancel' then 0
            else
            case when t1.type = 'out_refund' then
            (t1.montototal)*(-1)
            else 
            t1.montototal end end as montototal
            from (select am.id,
                am.move_type as type,
                am.invoice_date as fecha,
                CASE WHEN am.move_type = 'in_invoice'
                        THEN am.ref
                        else am.name end AS factura,
                am.state,
                am.journal_id,
                am.company_id,
                rc.currency_id,
                rp.name AS empresa,
                rp.id as branch_ids,
                rb."name" as sucursal,
                rp.vat AS rtn,
                	case when am.currency_id = 2 then (select (sum(aml.price_subtotal) / rcr2.rate)
                    from account_move_line aml
                    left join account_move am3 on am3.id = aml.move_id 
                    left join res_currency_rate rcr2 on rcr2.currency_id = am3.currency_id 
                    left join account_move_line_account_tax_rel amlatr on amlatr.account_move_line_id = aml.id
                    left join account_tax at2 on amlatr.account_tax_id  = at2.id 
                    where   aml.account_id <> '51' and aml.account_id <> '881' and aml.move_id  = am.id  and at2."name" = 'ISV 15%' 
                    and to_date(to_char(rcr2.name,'YYYY/MM/DD'),'YYYY/MM/DD')  = to_date(to_char(am3.date,'YYYY/MM/DD'),'YYYY/MM/DD')
                    group by rcr2.rate)
                    else 
                    (select sum(aml.price_subtotal)
                    from account_move_line aml
                    left join account_move am3 on am3.id = aml.move_id 
                    left join res_currency_rate rcr2 on rcr2.currency_id = am3.currency_id 
                    left join account_move_line_account_tax_rel amlatr on amlatr.account_move_line_id = aml.id
                    left join account_tax at2 on amlatr.account_tax_id  = at2.id 
                    where   aml.account_id <> '51' and aml.account_id <> '881' and aml.move_id  = am.id  and at2."name" = 'ISV 15%' 
                    group by rcr2.rate) end as Gravado15 ,
                    case when am.currency_id = 2 then (select (sum(aml.price_total) / rcr2.rate)
                    from account_move_line aml
                    left join account_move am3 on am3.id = aml.move_id 
                    left join res_currency_rate rcr2 on rcr2.currency_id = am3.currency_id 
                    left join account_move_line_account_tax_rel amlatr on amlatr.account_move_line_id = aml.id
                    left join account_tax at2 on amlatr.account_tax_id  = at2.id 
                    where   aml.account_id <> '51' and aml.account_id <> '881' and aml.move_id  = am.id  and at2."name" = 'ISV 15%' 
                    and to_date(to_char(rcr2.name,'YYYY/MM/DD'),'YYYY/MM/DD')  = to_date(to_char(am3.date,'YYYY/MM/DD'),'YYYY/MM/DD')
                    group by rcr2.rate)
                    else 
                    (select sum(aml.price_total)
                    from account_move_line aml
                    left join account_move am3 on am3.id = aml.move_id 
                    left join res_currency_rate rcr2 on rcr2.currency_id = am3.currency_id 
                    left join account_move_line_account_tax_rel amlatr on amlatr.account_move_line_id = aml.id
                    left join account_tax at2 on amlatr.account_tax_id  = at2.id 
                    where   aml.account_id <> '51' and aml.account_id <> '881' and aml.move_id  = am.id  and at2."name" = 'ISV 15%' 
                    group by rcr2.rate) end  as Gravado15ISV,
                    (select sum(aml.price_subtotal)
                    from account_move_line aml
                    left join account_move_line_account_tax_rel amlatr on amlatr.account_move_line_id = aml.id
                    left join account_tax at2 on amlatr.account_tax_id  = at2.id 
                    where   aml.account_id <> '51' and aml.account_id <> '881' and aml.move_id  = am.id  and at2."name" = 'ISV 18%') as Gravado18 ,
                    (select sum(aml.price_total)
                    from account_move_line aml
                    left join account_move_line_account_tax_rel amlatr on amlatr.account_move_line_id = aml.id
                    left join account_tax at2 on amlatr.account_tax_id  = at2.id 
                    where   aml.account_id <> '51' and aml.account_id <> '881' and aml.move_id  = am.id  and at2."name" = 'ISV 18%') as Gravado18ISV,
                    (select sum(aml.price_total)
                    from account_move_line aml
                    left join account_move_line_account_tax_rel amlatr on amlatr.account_move_line_id = aml.id
                    left join account_tax at2 on amlatr.account_tax_id  = at2.id 
                    where   aml.account_id <> '51' and aml.account_id <> '881' and aml.move_id  = am.id  and ( at2."name" = 'EXE')) as exento,
                    (select sum(aml.price_total)
                    from account_move_line aml
                    left join account_move_line_account_tax_rel amlatr on amlatr.account_move_line_id = aml.id
                    left join account_tax at2 on amlatr.account_tax_id  = at2.id 
                    where   aml.account_id <> '51' and aml.account_id <> '881' and aml.move_id  = am.id  and at2."name" = 'EXO') as exonerado,
                    (select sum(aml.price_total)
                    from account_move_line aml
                    left join account_move_line_account_tax_rel amlatr on amlatr.account_move_line_id = aml.id
                    left join account_tax at2 on amlatr.account_tax_id  = at2.id 
                    where   aml.account_id <> '51' and aml.account_id <> '881' and aml.move_id  = am.id  and at2."name" = 'EXEIMP') as exeimportacion,
                    (select sum(aml.price_total)
                    from account_move_line aml
                    left join account_move_line_account_tax_rel amlatr on amlatr.account_move_line_id = aml.id
                    left join account_tax at2 on amlatr.account_tax_id  = at2.id 
                    where   aml.account_id <> '51' and aml.account_id <> '881' and aml.move_id  = am.id  and at2."name" = 'EXEXPORT') as exexportaciones,
                    (select sum(aml.price_total)
                    from account_move_line aml
                    left join account_move_line_account_tax_rel amlatr on amlatr.account_move_line_id = aml.id
                    left join account_tax at2 on amlatr.account_tax_id  = at2.id 
                    where   aml.account_id <> '51' and aml.account_id <> '881' and aml.move_id  = am.id  and at2."name" = 'ISVIMP') as isvimportacion,
                    case when am.currency_id = 2
                    then am.amount_total_signed * (-1)
                    else 
                    am.amount_total end as montototal,
                    (select rcr.rate
                    from res_currency_rate rcr 
                    inner join account_move am2 on am2.currency_id = rcr.currency_id
                    where rcr.currency_id = am2.currency_id 
                    and to_date(to_char(rcr.name,'YYYY/MM/DD'),'YYYY/MM/DD')  = to_date(to_char(am2.date,'YYYY/MM/DD'),'YYYY/MM/DD') and am2."name" = am.name
                    limit 1) as moneda,
                    am.currency_id as moneda_id
            from account_move am 
            left join res_partner as rp on am.partner_id = rp.id
            left join res_company as rc on am.company_id = rc.id
            left join account_journal as aj on am.journal_id = aj.id
            left join res_branch rb  on am.branch_id = rb.id
            where coalesce (am.l10n_latam_document_type_id,0) <> 24 and aj.name in ('FACTURA DE CONTADO LOS ANDES',
            					'FACTURA DE CONTADO CIRCUNVALACION',
            					'FACTURA DE CONTADO TEGUCIGALPA',
            					'FACTURA DE CONTADO CHOLUTECA',
            					'FACTURA DE CONTADO COMAYAGUA',
            					'FACTURA DE CREDITO LOS ANDES',
            					'FACTURA DE CREDITO TEGUCIGALPA',
            					'FACTURA DE CREDITO CHOLUTECA',
            					'FACTURA DE PROVEEDORES',
            					'FACTURAS OTRAS COMPRAS',
            					'FACTURAS DUA',
            					'FACTURAS DE COMPRAS GASTOS VARIOS')
            and am.state in ('posted','cancel')) as t1) as A where A.factura ='006-001-01-00002429'
        """ # noqa
        sql = """CREATE or REPLACE VIEW %s as (%s)""" % (self._table, query)
        cr.execute(sql)
