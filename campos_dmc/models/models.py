# -*- coding: utf-8 -*-

from odoo import models, fields, api


class campos_dmc(models.Model):
    #_name = 'campos_dmc.campos_dmc'
    _inherit = "account.move"

    cai = fields.Char(string="CAI")
    establecimiento = fields.Char(string="Establecimiento")
    punto_emision = fields.Char(string="Punto de Emision")
    tipo_documento = fields.Char(string="Tipo de Documento")
    numeracion_correlativo = fields.Char(string="Numeracion Correlativo")
    compra_con_oce = fields.Selection(selection=[('si','SI'),('no','NO')], default='no', string="Compra con OCE")
    resolucion_oce = fields.Char(string="Resolucion OCE")
    fecha_de_resolucion = fields.Date(string='Fecha de Resolucion')
    tipo_documento_sar = fields.Selection(selection=[('1','Recibos Públicos'),('2','Documentos del sistema financiero y Seguros'),
                                                ('3','Boletos del transporte aéreo'),('4','Otros autorizados por el SAR')], string="Tipo de Documento SAR")
    numero_de_dua = fields.Char(string="Numro de DUA")
    numero_de_boletin = fields.Char(string="Número de Boletín")
    incluir_en_dmc = fields.Selection(selection=[('s','S'),('n','N')], default='s', string="Incluir en DMC")