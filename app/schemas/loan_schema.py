from marshmallow import Schema, fields

class LoanSchema(Schema):
    id = fields.Int(dump_only=True)
    equipment_id = fields.Int(required=True)
    user_id = fields.Int(required=True)
    quantity = fields.Int(required=True)
    status = fields.Str()
    request_date = fields.DateTime()
    approve_date = fields.DateTime()
    due_date = fields.DateTime()
    return_date = fields.DateTime()
    condition_on_return = fields.Str()
    notes = fields.Str()

    equipment_name = fields.Method("get_equipment_name")
    student_name = fields.Method("get_student_name")

    def get_equipment_name(self, obj):
        try:
            return obj.equipment.name if obj.equipment else None
        except Exception:
            return None

    def get_student_name(self, obj):
        try:
            return obj.user.name if obj.user else None
        except Exception:
            return None
