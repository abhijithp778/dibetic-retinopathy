from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import logging
from werkzeug.utils import secure_filename
from config import Config
from models.model_loader import EnsembleDRPredictor, get_device

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)
CORS(app)

# Initialize model
try:
    device = get_device()
    predictor = EnsembleDRPredictor(
        efficientnet_path=Config.EFFICIENTNET_MODEL_PATH,
        resnet_path=Config.RESNET_MODEL_PATH,
        device=device
    )
    logger.info("Models loaded successfully")
except Exception as e:
    logger.warning(f"Models not yet available: {e}")
    predictor = None

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'message': 'Server is running',
        'models_ready': predictor is not None
    })

@app.route('/api/classes', methods=['GET'])
def get_classes():
    """Get list of DR classes"""
    return jsonify({
        'classes': Config.DR_CLASSES,
        'total_classes': len(Config.DR_CLASSES)
    })

@app.route('/api/predict', methods=['POST'])
def predict():
    """
    Process image and return DR prediction
    Expected: multipart/form-data with 'file' field
    """
    try:
        # Check if model is ready
        if predictor is None:
            return jsonify({
                'error': 'Models not yet loaded. Please train models first.',
                'status': 'error'
            }), 503
        
        # Check if file is in request
        if 'file' not in request.files:
            return jsonify({
                'error': 'No file provided',
                'status': 'error'
            }), 400
        
        file = request.files['file']
        
        # Check if file has filename
        if file.filename == '':
            return jsonify({
                'error': 'No file selected',
                'status': 'error'
            }), 400
        
        # Check if file is allowed
        if not allowed_file(file.filename):
            return jsonify({
                'error': f'File type not allowed. Allowed types: {", ".join(Config.ALLOWED_EXTENSIONS)}',
                'status': 'error'
            }), 400
        
        # Save file
        filename = secure_filename(file.filename)
        filepath = os.path.join(Config.UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        # Make prediction
        result = predictor.predict(filepath)
        
        # Add metadata
        result['status'] = 'success'
        result['file'] = filename
        
        # Clean up uploaded file
        try:
            os.remove(filepath)
        except:
            pass
        
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"Error during prediction: {str(e)}")
        return jsonify({
            'error': str(e),
            'status': 'error'
        }), 500

@app.route('/api/batch-predict', methods=['POST'])
def batch_predict():
    """
    Process multiple images
    Expected: multipart/form-data with multiple 'files' fields
    """
    try:
        if predictor is None:
            return jsonify({
                'error': 'Models not yet loaded',
                'status': 'error'
            }), 503
        
        if 'files' not in request.files:
            return jsonify({
                'error': 'No files provided',
                'status': 'error'
            }), 400
        
        files = request.files.getlist('files')
        results = []
        
        for file in files:
            try:
                if file and allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    filepath = os.path.join(Config.UPLOAD_FOLDER, filename)
                    file.save(filepath)
                    
                    result = predictor.predict(filepath)
                    result['file'] = filename
                    result['status'] = 'success'
                    results.append(result)
                    
                    try:
                        os.remove(filepath)
                    except:
                        pass
            except Exception as e:
                results.append({
                    'file': file.filename,
                    'status': 'error',
                    'error': str(e)
                })
        
        return jsonify({
            'status': 'success',
            'total': len(files),
            'processed': len([r for r in results if r.get('status') == 'success']),
            'results': results
        }), 200
        
    except Exception as e:
        logger.error(f"Error during batch prediction: {str(e)}")
        return jsonify({
            'error': str(e),
            'status': 'error'
        }), 500

@app.route('/api/info', methods=['GET'])
def get_info():
    """Get application information"""
    return jsonify({
        'name': 'Diabetic Retinopathy Detection System',
        'version': '1.0.0',
        'models': ['EfficientNetB0', 'ResNet50'],
        'ensemble_method': 'Weighted Average (50-50)',
        'num_classes': 5,
        'classes': Config.DR_CLASSES,
        'max_file_size_mb': Config.MAX_CONTENT_LENGTH / (1024 * 1024),
        'allowed_formats': list(Config.ALLOWED_EXTENSIONS)
    })

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'error': 'Endpoint not found',
        'status': 'error'
    }), 404

@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Internal server error: {str(error)}")
    return jsonify({
        'error': 'Internal server error',
        'status': 'error'
    }), 500

if __name__ == '__main__':
    app.run(host=Config.HOST, port=Config.PORT, debug=Config.DEBUG)
