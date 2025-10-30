from marshmallow import Schema, fields

class EquipmentSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True)
    category = fields.Str(required=True)
    quantity_total = fields.Int(required=True)
    quantity_available = fields.Int()
    condition_status = fields.Str()
    location = fields.Str()
    added_by = fields.Int()
    photo_url = fields.Str()
    added_at = fields.DateTime()
