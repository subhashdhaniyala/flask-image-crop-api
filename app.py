```python
import os
import uuid
import logging

from flask import Flask, jsonify, request
from utils.image_utils import allowed_file, crop_image

app = Flask(__name__)

app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)


@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'ok',
        'message': 'API is healthy'
    }), 200


@app.route('/crop', methods=['POST'])
def crop():

    # Check file exists
    if 'file' not in request.files:
        return jsonify({
            'status': 'error',
            'message': 'No file uploaded'
        }), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({
            'status': 'error',
            'message': 'No file selected'
        }), 400

    # Validate file type
    if not allowed_file(file.filename):
        return jsonify({
            'status': 'error',
            'message': 'Invalid file type'
        }), 400

    # Required fields
    required_fields = [
        'output_dir',
        'x1', 'y1', 'width1', 'height1',
        'x2', 'y2', 'width2', 'height2'
    ]

    missing = [f for f in required_fields if f not in request.form]

    if missing:
        return jsonify({
            'status': 'error',
            'message': f'Missing fields: {", ".join(missing)}'
        }), 400

    # Parse coordinates
    try:

        output_dir = request.form['output_dir']

        x1 = int(request.form['x1'])
        y1 = int(request.form['y1'])
        width1 = int(request.form['width1'])
        height1 = int(request.form['height1'])

        x2 = int(request.form['x2'])
        y2 = int(request.form['y2'])
        width2 = int(request.form['width2'])
        height2 = int(request.form['height2'])

    except ValueError:

        return jsonify({
            'status': 'error',
            'message': 'Coordinates must be integers'
        }), 400

    # Create output directory
    os.makedirs(output_dir, exist_ok=True)

    # Save uploaded image temporarily
    ext = file.filename.rsplit('.', 1)[1].lower()

    uploaded_name = f"{uuid.uuid4().hex}.{ext}"

    save_path = os.path.join(
        app.config['UPLOAD_FOLDER'],
        uploaded_name
    )

    file.save(save_path)

    logger.info(f"File saved: {save_path}")

    try:

        # Crop first image
        cover1 = crop_image(
            save_path,
            x1, y1,
            width1, height1
        )

        # Crop second image
        cover2 = crop_image(
            save_path,
            x2, y2,
            width2, height2
        )

        # Final output paths
        cover1_path = os.path.join(
            output_dir,
            'cover1.jpg'
        )

        cover2_path = os.path.join(
            output_dir,
            'cover2.jpg'
        )

        # Save cropped images
        cover1.save(
            cover1_path,
            format='JPEG',
            quality=95
        )

        cover2.save(
            cover2_path,
            format='JPEG',
            quality=95
        )

        logger.info("Both covers generated successfully")

        return jsonify({
            'status': 'success',
            'cover1': cover1_path,
            'cover2': cover2_path
        }), 200

    except ValueError as e:

        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 400

    except Exception as e:

        logger.exception("Crop failed")

        return jsonify({
            'status': 'error',
            'message': 'Failed to process image'
        }), 500

    finally:

        # Delete temporary uploaded image
        if os.path.exists(save_path):
            os.remove(save_path)


@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'status': 'error',
        'message': 'Route not found'
    }), 404


@app.errorhandler(413)
def file_too_large(error):
    return jsonify({
        'status': 'error',
        'message': 'File too large. Max 16MB'
    }), 413


@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        'status': 'error',
        'message': 'Internal server error'
    }), 500


if __name__ == '__main__':
    app.run(debug=True)
```
