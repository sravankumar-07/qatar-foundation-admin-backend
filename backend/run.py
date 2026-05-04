"""
Simple run script for the Flask application
"""
import os
from app import create_app

if __name__ == '__main__':
    # Load environment variables from .env file if it exists
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass
    
    # Create and run the app
    app = create_app()
    
    # Get configuration from environment
    host = os.environ.get('FLASK_HOST', '0.0.0.0')
    port = int(os.environ.get('FLASK_PORT', 5000))
    debug = os.environ.get('FLASK_ENV', 'development') == 'development'
    
    print(f"Starting Qatar Foundation Admin Portal Backend...")
    print(f"Environment: {os.environ.get('FLASK_ENV', 'development')}")
    print(f"Server running on http://{host}:{port}")
    print(f"Health check: http://{host}:{port}/health")
    print(f"API Base URL: http://{host}:{port}/api")
    
    app.run(host=host, port=port, debug=debug)
