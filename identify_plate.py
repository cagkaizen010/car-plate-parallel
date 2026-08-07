import cv2
import numpy as np

# synthetic templates
TEMPLATES = {}
CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
TEMPLATE_WIDTH = 30
TEMPLATE_HEIGHT = 40

def _init_templates():
    for char in CHARS:
        img = np.zeros((60, 60), dtype=np.uint8)
        cv2.putText(img, char, (10, 45), cv2.FONT_HERSHEY_DUPLEX, 1.4, 255, 2)
        
        x, y, w, h = cv2.boundingRect(img)
        if w > 0 and h > 0:
            cropped = img[y:y+h, x:x+w]
            TEMPLATES[char] = cv2.resize(cropped, (TEMPLATE_WIDTH, TEMPLATE_HEIGHT))

_init_templates()

def identify_characters(cropped_plate_gray):
    if cropped_plate_gray is None or cropped_plate_gray.size == 0:
        return "NO_PLATE_DETECTED"

    plate_h, plate_w = cropped_plate_gray.shape

    # image enhancement through blur and adaptive thresholding
    blur = cv2.GaussianBlur(cropped_plate_gray, (3, 3), 0)
    thresh = cv2.adaptiveThreshold(
        blur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 15, 5
    )

    # remove noise
    kernel = np.ones((2, 2), np.uint8)
    thresh = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel, iterations=1)

    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    char_bounding_boxes = []
    for c in contours:
        x, y, w, h = cv2.boundingRect(c)
        aspect_ratio = w / float(h)
        
        # 3. Dynamic Proportional Filtering
        if (plate_h * 0.35) < h < (plate_h * 0.95):
            if 0.15 < aspect_ratio < 1.0: 
                char_bounding_boxes.append((x, y, w, h))
                
    char_bounding_boxes = sorted(char_bounding_boxes, key=lambda b: b[0])
    
    plate_text = ""
    for (x, y, w, h) in char_bounding_boxes:
        char_roi = thresh[y:y+h, x:x+w]
        char_roi = cv2.resize(char_roi, (TEMPLATE_WIDTH, TEMPLATE_HEIGHT))
        
        best_match = ""
        best_score = -1
        
        for char, template in TEMPLATES.items():
            res = cv2.matchTemplate(char_roi, template, cv2.TM_CCOEFF_NORMED)
            _, max_val, _, _ = cv2.minMaxLoc(res)
            
            if max_val > best_score:
                best_score = max_val
                best_match = char
        
        if best_score > 0.30:
            plate_text += best_match
            
    return plate_text if plate_text else "NO_PLATE_DETECTED"