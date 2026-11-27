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