from odoo import models, fields, api
from datetime import timedelta

from odoo.exceptions import UserError


class EstatePropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "Estate Property Offer"
    _order = "price desc"

    price = fields.Float()
    status = fields.Selection([('draft', 'Draft'), ('accepted', 'Accepted'), ('refused', 'Refused')],
                              default='draft', copy=False)
    partner_id = fields.Many2one('res.partner', required=True)
    property_id = fields.Many2one('estate.property', required=True)
    validity = fields.Integer(default=7)
    date_deadline = fields.Date(compute='_compute_deadline', inverse='_inverse_deadline', required=True)
    property_type_id = fields.Many2one(related='property_id.property_type_id', store=True)

    @api.depends('validity', 'create_date')
    def _compute_deadline(self):
        for record in self:
            date = (
                record.create_date.date()
                if record.create_date
                else fields.Date.today()
            )
            record.date_deadline = date + timedelta(days=record.validity)

    def _inverse_deadline(self):
        for record in self:
            date = (
                record.create_date.date()
                if record.create_date
                else fields.Date.today()
            )
            record.validity = (record.date_deadline - date).days

    def action_accept(self):
        for record in self:
            accepted_offers = record.property_id.offer_ids.filtered(lambda offer: offer.status == 'accepted'
                                                                                 and offer != record)
            if accepted_offers:
                raise UserError('Another offer has already been accepted for this property.')
            if record.status != 'refused':
                record.status = 'accepted'
                record.property_id.selling_price = record.price
                record.property_id.partner_id = record.partner_id
                record.property_id.state = 'offer_accepted'
        return True

    def action_refuse(self):
        for record in self:
            if record.status != 'accepted':
                record.status = 'refused'
        return True

    _check_price = models.Constraint(
        'CHECK(price > 0)',
        'The offer price must be greater than 0',
    )

    @api.model_create_multi
    def create(self, vals_list):
        max_prices = {}
        for vals in vals_list:
            missing = [name for name in('property_id', 'price') if name not in vals]
            defaults = self.default_get(missing) if missing else {}
            property_id = vals.get('property_id', defaults.get('property_id'))
            price = vals.get('price', defaults.get('price', 0.0))
            if not property_id:
                raise UserError('Select a property for the offer.')
            if property_id not in max_prices:
                property_record = self.env['estate.property'].browse(property_id)
                max_prices[property_id] = property_record.best_price

            if price < max_prices[property_id]:
                raise UserError('The offer must be at least as high as the best existing offer.')
            max_prices[property_id] = price
        offers = super().create(vals_list)
        for offer in offers:
            offer.property_id.state = 'offer_received'
        return offers