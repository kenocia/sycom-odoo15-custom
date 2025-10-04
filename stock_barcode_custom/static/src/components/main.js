/** @odoo-module **/

import BarcodePickingModel from '@stock_barcode_custom/models/barcode_picking_model';
import MainComponent from '@stock_barcode/components/main';
import { patch } from 'web.utils';

patch(MainComponent.prototype, 'stock_barcode_custom_main', {

    async print(action, method) {
        //await this.env.model.save();
        console.log('methot_new: '+ method);
        const options = this.env.model._getPrintOptions();
        if (options.warning) {
            return this.env.model.notification.add(options.warning, { type: 'warning' });
        }
        if (!action && method) {
            action = await this.orm.call(
                this.props.model,
                method,
                [[this.props.id]]
            );
        }
        this.trigger('do-action', { action, options });
    },

    async validate(ev) {
        this._super(...arguments);
        ev.stopPropagation();
        //console.log('error: pasa por aqui');
        //await this.env.model.print(false, 'print_picking_custom');
        await this.print(false, 'print_picking_custom');
    },


});

