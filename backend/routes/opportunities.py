from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from services.opportunity_service import OpportunityService
from utils.validators import Validators

opportunities_bp = Blueprint('opportunities', __name__)

@opportunities_bp.route('', methods=['POST'])
@login_required
def create_opportunity():
    """Create a new opportunity"""
    try:
        data = request.get_json()
        
        # Validate opportunity data
        valid, error = Validators.validate_opportunity_data(data)
        if not valid:
            return jsonify({'error': error, 'status': 400}), 400
        
        # Create opportunity
        opportunity, error = OpportunityService.create_opportunity(current_user.id, data)
        
        if error:
            return jsonify({'error': error, 'status': 400}), 400
        
        return jsonify({
            'message': 'Opportunity created successfully',
            'opportunity': opportunity.to_dict()
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e), 'status': 500}), 500

@opportunities_bp.route('', methods=['GET'])
@login_required
def get_opportunities():
    """Retrieve all opportunities for authenticated admin"""
    try:
        opportunities = OpportunityService.get_admin_opportunities(current_user.id)
        
        return jsonify({
            'opportunities': [opp.to_dict() for opp in opportunities]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e), 'status': 500}), 500

@opportunities_bp.route('/<int:opportunity_id>', methods=['GET'])
@login_required
def get_opportunity(opportunity_id):
    """Retrieve specific opportunity details"""
    try:
        opportunity, error = OpportunityService.get_opportunity(opportunity_id, current_user.id)
        
        if error:
            if error == "Opportunity not found":
                return jsonify({'error': error, 'status': 404}), 404
            else:
                return jsonify({'error': error, 'status': 403}), 403
        
        return jsonify({
            'opportunity': opportunity.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e), 'status': 500}), 500

@opportunities_bp.route('/<int:opportunity_id>', methods=['PUT'])
@login_required
def update_opportunity(opportunity_id):
    """Update existing opportunity"""
    try:
        data = request.get_json()
        
        # Validate updated data (allow partial updates)
        if 'category' in data:
            valid, error = Validators.validate_category(data['category'])
            if not valid:
                return jsonify({'error': error, 'status': 400}), 400
        
        if 'max_applicants' in data:
            valid, error = Validators.validate_max_applicants(data['max_applicants'])
            if not valid:
                return jsonify({'error': error, 'status': 400}), 400
        
        if 'start_date' in data:
            valid, error = Validators.validate_date(data['start_date'])
            if not valid:
                return jsonify({'error': error, 'status': 400}), 400
        
        # Update opportunity
        opportunity, error = OpportunityService.update_opportunity(opportunity_id, current_user.id, data)
        
        if error:
            if error == "Opportunity not found":
                return jsonify({'error': error, 'status': 404}), 404
            else:
                return jsonify({'error': error, 'status': 403}), 403
        
        return jsonify({
            'message': 'Opportunity updated successfully',
            'opportunity': opportunity.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e), 'status': 500}), 500

@opportunities_bp.route('/<int:opportunity_id>', methods=['DELETE'])
@login_required
def delete_opportunity(opportunity_id):
    """Delete an opportunity"""
    try:
        success, error = OpportunityService.delete_opportunity(opportunity_id, current_user.id)
        
        if not success:
            if error == "Opportunity not found":
                return jsonify({'error': error, 'status': 404}), 404
            else:
                return jsonify({'error': error, 'status': 403}), 403
        
        return jsonify({'message': 'Opportunity deleted successfully'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e), 'status': 500}), 500
