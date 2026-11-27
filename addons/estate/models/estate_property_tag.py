from odoo import models, fields


class EstatePropertyTag(models.Model):
    _name = "estate.property.tag"
    _description = "Estate Property Tag"
    _order = "name"

    name = fields.Char(required=True)

    _sql_unique_name = models.Constraint(
        'UNIQUE(name)',
        'The tag name must be unique.',
    )

    color = fields.Integer(string="Color")