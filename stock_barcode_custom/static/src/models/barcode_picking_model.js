/** @odoo-module **/

import BarcodePickingModel from '@stock_barcode/models/barcode_picking_model';

import { patch } from 'web.utils';
import { _t } from 'web.core';
/*
export default class BarcodePickingModelCustom extends BarcodePickingModel {
    _getCommands() {
        console.log('_getCommands: ');
        return Object.assign(super._getCommands(), {
            'O-BTN.print-opc': this.print.bind(this, false, 'print_picking_custom'),
        });
     }

};
*/
patch(BarcodePickingModel.prototype, 'stock_barcode_custom_barcode_picking_model', {

        get printButtons() {
            const buttons = [
                {
                    name: _t("Print Picking Operations"),
                    class: 'o_print_picking',
                    method: 'do_print_picking',
                }, {
                    name: _t("Print Delivery Slip"),
                    class: 'o_print_delivery_slip',
                    method: 'action_print_delivery_slip',
                }, {
                    name: _t("Print Barcodes PDF"),
                    class: 'o_print_barcodes_pdf',
                    method: 'action_print_barcode_pdf',
                },
            ];
            //
            //if (this.canScrap) {
            //    buttons.push({
            //        name: _t("Scrap"),
            //        class: 'o_scrap',
            //        method: 'button_scrap',
            //    });
            //}

            return buttons;
        }

});
