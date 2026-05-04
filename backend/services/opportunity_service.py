from datetime import datetime
from app import db
from models.opportunity import Opportunity

class OpportunityService:
    """Handles opportunity business logic"""
    
    @staticmethod
    def create_opportunity(admin_id, data):
        """
        Create a new opportunity for an admin.
        Returns: (opportunity, error_message)
        """
        opportunity = Opportunity.from_dict(data)
        opportunity.admin_id = admin_id
        
        db.session.add(opportunity)
        db.session.commit()
        
        return opportunity, None
    
    @staticmethod
    def get_admin_opportunities(admin_id):
        """
        Retrieve all opportunities for an admin.
        Returns: list of opportunities
        """
        return Opportunity.query.filter_by(admin_id=admin_id).all()
    
    @staticmethod
    def get_opportunity(opportunity_id, admin_id):
        """
        Retrieve a specific opportunity with ownership verification.
        Returns: (opportunity, error_message)
        """
        opportunity = Opportunity.query.get(opportunity_id)
        
        if not opportunity:
            return None, "Opportunity not found"
        
        if opportunity.admin_id != admin_id:
            return None, "Unauthorized access to opportunity"
        
        return opportunity, None
    
    @staticmethod
    def update_opportunity(opportunity_id, admin_id, data):
        """
        Update an opportunity with ownership verification.
        Returns: (opportunity, error_message)
        """
        opportunity, error = OpportunityService.get_opportunity(opportunity_id, admin_id)
        
        if error:
            return None, error
        
        # Update fields
        for key, value in data.items():
            if hasattr(opportunity, key) and key != 'id' and key != 'admin_id':
                if key == 'start_date' and isinstance(value, str):
                    value = datetime.fromisoformat(value).date()
                setattr(opportunity, key, value)
        
        # Update timestamp
        opportunity.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return opportunity, None
    
    @staticmethod
    def delete_opportunity(opportunity_id, admin_id):
        """
        Delete an opportunity with ownership verification.
        Returns: (success, error_message)
        """
        opportunity, error = OpportunityService.get_opportunity(opportunity_id, admin_id)
        
        if error:
            return False, error
        
        db.session.delete(opportunity)
        db.session.commit()
        
        return True, None
