/** @odoo-module **/

import ViewsWidget from '@stock_barcode/widgets/views_widget';
import {_t} from "web.core";
import { patch } from 'web.utils';

patch(ViewsWidget.prototype, 'stock_barcode_custom_barcode_picking_widget', {
    _onClickSave: async function (ev) {
        ev.stopPropagation();
        let qty_done = $('input[name="qty_done"]').val();
        let product_uom_qty = $('[name="product_uom_qty"]').text();
        //console.log('product_uom_qty: '+ product_uom_qty );
        if ( parseFloat(qty_done)  > parseFloat(product_uom_qty) ){
            alert("No puede ingresar una cantidad Mayor a lo solicitado!");
        }
        else{
            await this.controller.saveRecord(this.controller.handle, {
                stayInEdit: true,
                reload: false,
            });
            const record = this.controller.model.get(this.controller.handle);
            this.trigger_up('refresh', { recordId: record.res_id });
        }
    }
});


