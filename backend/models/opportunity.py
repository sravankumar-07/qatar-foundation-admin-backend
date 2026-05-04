from datetime import datetime
from app import db

class Opportunity(db.Model):
    """
    Represents a volunteer opportunity created by an admin.
    """
    __tablename__ = 'opportunities'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    duration = db.Column(db.String(100), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    description = db.Column(db.Text, nullable=False)
    skills = db.Column(db.String(500), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    future_opportunities = db.Column(db.Boolean, default=False)
    max_applicants = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Foreign key to admin
    admin_id = db.Column(db.Integer, db.ForeignKey('admins.id'), nullable=False, index=True)
    
    def to_dict(self):
        """Serialize opportunity data"""
        return {
            'id': self.id,
            'name': self.name,
            'duration': self.duration,
            'start_date': self.start_date.isoformat(),
            'description': self.description,
            'skills': self.skills,
            'category': self.category,
            'future_opportunities': self.future_opportunities,
            'max_applicants': self.max_applicants,
            'admin_id': self.admin_id,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
    
    @staticmethod
    def from_dict(data):
        """Create opportunity instance from dictionary"""
        # Parse date string to date object
        start_date = data.get('start_date')
        if isinstance(start_date, str):
            start_date = datetime.fromisoformat(start_date).date()
        
        return Opportunity(
            name=data.get('name'),
            duration=data.get('duration'),
            start_date=start_date,
            description=data.get('description'),
            skills=data.get('skills'),
            category=data.get('category'),
            future_opportunities=data.get('future_opportunities', False),
            max_applicants=data.get('max_applicants')
        )
    
    def __repr__(self):
        return f'<Opportunity {self.name}>'
