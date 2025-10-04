# -*- coding: utf-8 -*-
import math
import re
from odoo import models, fields, api


class campos_prod(models.Model):
    _inherit = 'product.product'

    @api.model
    def create(self, vals):
        res = super(campos_prod, self).create(vals)
        ean = generate_ean(str(res.id))
        res.referencia_producto = ean
        return res


def ean_checksum(eancode):
    """returns the checksum of an ean string of length 13, returns -1 if
    the string has the wrong length"""
    if len(eancode) != 13:
        return -1
    oddsum = 0
    evensum = 0
    eanvalue = eancode
    reversevalue = eanvalue[::-1]
    finalean = reversevalue[1:]

    for i in range(len(finalean)):
        if i % 2 == 0:
            oddsum += int(finalean[i])
        else:
            evensum += int(finalean[i])
    total = (oddsum * 3) + evensum

    check = int(10 - math.ceil(total % 10.0)) % 10
    return check


def check_ean(eancode):
    """devuelve True si eancode es una cadena ean13 válida o nulo"""
    if not eancode:
        return True
    if len(eancode) != 13:
        return False
    try:
        int(eancode)
    except:
        return False
    return ean_checksum(eancode) == int(eancode[-1])


def generate_ean(ean):
    
    if not ean:
        return "0000000000000"
    ean = re.sub("[A-Za-z]", "0", ean)
    ean = re.sub("[^0-9]", "", ean)
    ean = ean[:13]
    if len(ean) < 13:
        ean = 'SYC-' 
    return ean[:-1] 

class camponuevotemplate(models.Model):
    _inherit ="product.template"

    descripcion_prov = fields.Char(string="Descripcion de Proveedor")
    garantia = fields.Integer(string="Meses de Garantia")
    referencia_producto = fields.Char(string="Codigo Producto")

    @api.model
    def create(self, vals_list):
        templates = super(camponuevotemplate, self).create(vals_list)
        ean = generate_ean(str(templates.id)) + str('-') + '0' * (8 - len(str(templates.id))) + str(templates.id)
        templates.referencia_producto = ean
        return templates
