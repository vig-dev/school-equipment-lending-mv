from app import db
from datetime import datetime

class Loan(db.Model):
    __tablename__ = "loans"

    id = db.Column(db.Integer, primary_key=True)
    equipment_id = db.Column(db.Integer, db.ForeignKey("equipment.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    status = db.Column(db.String(30), default="requested")  # requested, approved, rejected, returned
    request_date = db.Column(db.DateTime, default=datetime.utcnow)
    approve_date = db.Column(db.DateTime)
    due_date = db.Column(db.DateTime)
    return_date = db.Column(db.DateTime)
    condition_on_return = db.Column(db.String(100))
    notes = db.Column(db.String(255))

    def __repr__(self):
        return f"<Loan user={self.user_id} equipment={self.equipment_id} status={self.status}>"

    # relationships
    equipment = db.relationship("Equipment", backref="loans")
    user = db.relationship("User", backref="loans")