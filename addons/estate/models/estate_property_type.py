from odoo import models, fields, api


class EstatePropertyType(models.Model):
    _name = "estate.property.type"
    _description = "Estate Property Type"
    _order = "sequence, name"

    name = fields.Char(required=True)

    _sql_unique_name = models.Constraint(
        'UNIQUE(name)',
        'The type name must be unique.',
    )

    property_ids = fields.One2many("estate.property", "property_type_id", string="Properties")
    sequence = fields.Integer('Sequence', default=1, help="Used to order stages. Lower is better.")
    offer_ids = fields.One2many("estate.property.offer", "property_type_id", string="Offers")
    offer_count = fields.Integer(compute='_count_offer_ids')

    @api.depends('offer_ids')
    def _count_offer_ids(self):
        for record in self:
            record.offer_count = len(record.offer_ids)




