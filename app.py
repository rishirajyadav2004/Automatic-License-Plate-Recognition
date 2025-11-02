import cv2
import pytesseract
from flask import Flask, request, jsonify, render_template
import mysql.connector
import numpy as np
from flask_cors import CORS
import traceback


app = Flask(__name__)
CORS(app)

# Setup Tesseract executable path
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# Database connection
def get_db_connection():
    try:
        db = mysql.connector.connect(
            host="localhost",
            user="root",
            password="Rishiraj@123",
            database="vehicle_info"
        )
        return db
    except mysql.connector.Error as err:
        print(f"Database connection error: {err}")
        return None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/detect_plate', methods=['POST'])
def detect_plate():
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image uploaded'}), 400

        file = request.files['image']
        nparr = np.frombuffer(file.read(), np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if img is None:
            return jsonify({'error': 'Unsupported image format or corrupted file'}), 400

        print("Image received successfully"

        # Detect license plate (assuming you already have a function for this)
        plate_img = detect_plate_opencv(img)

        if plate_img is None:
            return jsonify({'error': 'No license plate detected'}), 400

        # Preprocess the detected license plate
        processed_plate_img = preprocess_image(plate_img)
        cv2.imwrite('debug_preprocessed_plate.jpg', processed_plate_img)  # Save for debugging

        # Perform OCR on the preprocessed image
        custom_config = r'--oem 3 --psm 7 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
        plate_number = pytesseract.image_to_string(processed_plate_img, config=custom_config).strip()

        # Print the recognized plate number to the terminal
        print(f"Recognized plate number: {plate_number}")

        if not plate_number:
            return jsonify({'error': 'Unable to read plate number'}), 400

        # Query database for plate number
        db = get_db_connection()
        if db is None:
            return jsonify({'error': 'Database connection failed'}), 500

        cursor = db.cursor()
        query = "SELECT * FROM vehicle_data WHERE plate_number = %s"
        cursor.execute(query, (plate_number,))
        vehicle_info = cursor.fetchone()

        if vehicle_info:
            response = {
                'plate_number': vehicle_info[0],
                'owner': vehicle_info[1],
                'vehicle_model': vehicle_info[2],
                'registration_date': vehicle_info[3]
            }
        else:
            response = {'error': 'Vehicle not found'}

        cursor.close()
        db.close()

        return jsonify(response)

    except Exception as e:
        print(f"An error occurred: {e}")
        traceback.print_exc()
        return jsonify({'error': 'An internal server error occurred'}), 500


def preprocess_image(img):
    """Preprocess the license plate image."""
    # Check the original image shape
    print(f"Original Image Shape: {img.shape}")

    # Convert image to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Apply Gaussian Blur to reduce noise
    blur = cv2.GaussianBlur(gray, (5, 5), 0)

    # Binarize the image (convert to black and white)
    _, binary = cv2.threshold(blur, 127, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)

    # Check the processed image shape
    print(f"Processed Image Shape: {binary.shape}")

    return binary

def detect_plate_opencv(img):
    """Detect license plate using OpenCV."""
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blurred, 100, 200)

    contours, _ = cv2.findContours(edges, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    for contour in contours:
        approx = cv2.approxPolyDP(contour, 0.02 * cv2.arcLength(contour, True), True)
        if len(approx) == 4:
            x, y, w, h = cv2.boundingRect(approx)
            aspect_ratio = w / float(h)
            if 2 < aspect_ratio < 5:
                print(f"Plate detected: x={x}, y={y}, w={w}, h={h}, aspect_ratio={aspect_ratio}")
                return img[y:y+h, x:x+w]
    print("No plate detected.")
    return None


if __name__ == '__main__':
    app.run(debug=True)
