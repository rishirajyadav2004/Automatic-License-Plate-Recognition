import cv2
from ultralytics import YOLO
import tensorflow as tf
import numpy as np
import matplotlib.pyplot as plt


image=r"D:\ALL PROJECTS\Updated_Vehicle_plate_Detection Project\models\test_img.jpeg.jpg"
# Load YOLOv8 model (Object Detection Model)
yolo_model_path = r"D:\ALL PROJECTS\Updated_Vehicle_plate_Detection Project\models\licence_plate_detection.pt"
yolo_model = YOLO(yolo_model_path)  # Path to your trained YOLO model weights


# Function to decode predictions (convert one-hot encoded prediction to actual text)
def decode_prediction(predictions, tokenizer, max_seq_length):
    decoded_texts = []
    for pred in predictions:
        decoded_text = []
        for char_pred in pred:
            # Find the index with the maximum probability (ignore padding)
            max_index = np.argmax(char_pred)
            
            # Skip padding (i.e., -1 or padding token index)
            if max_index != 0:  
                decoded_text.append(tokenizer.index_word[max_index])
        
        # Join the decoded characters and add to the list
        decoded_texts.append(''.join(decoded_text))
    
    return decoded_texts

# Function to detect license plates and recognize text
def detect_and_draw_bounding_boxes(image_path, yolo_model):
    # Read the image
    image = cv2.imread(image_path)
    
    # Perform detection using YOLO model
    results = yolo_model(image)
    
    # Extract the first result from the results (results is a list)
    result = results[0]
    
    # Extract bounding box coordinates and labels
    boxes = result.boxes  # Now we have access to the boxes attribute
    
    # If there are any detected objects
    if len(boxes) > 0:
        for box in boxes:
            # Extract coordinates (x1, y1, x2, y2) for bounding box from 'xyxy'
            x1, y1, x2, y2 = map(int, box.xyxy[0])  # Extract coordinates from `xyxy`
            
            # Confidence score for this detection
            confidence = box.conf[0]  # Confidence score for each prediction
            
            # Get the label from the names dictionary
            label = result.names[int(box.cls[0])]  # Convert class id to label
            
            # Draw the bounding box on the image with blue color
            cv2.rectangle(image, (x1, y1), (x2, y2), (255, 0, 0), 2)  # Blue color box with thickness of 2
            
            # Crop the image using bounding box coordinates
            cropped_image = image[y1:y2, x1:x2]
            cv2.imwrite("cropped_test_image.jpg", cropped_image)
            
            
            
    # Convert BGR image to RGB for displaying using matplotlib
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    
    # Display the image with bounding boxes using matplotlib
    plt.imshow(image_rgb)
    plt.axis('off')  # Hide axes
    plt.show()


# Call the function to detect bounding boxes, recognize text, and display the result
detect_and_draw_bounding_boxes(image, yolo_model)
