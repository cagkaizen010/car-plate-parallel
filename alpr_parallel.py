import os
import time
import argparse
import csv
import concurrent.futures
import numpy as np
import pytesseract
import cv2  # If meron error, run sudo apt install libgl1
import imutils
import kagglehub
# pytesseract.pytesseract.tesseract_cmd = r'.\Tesseract-OCR\tesseract.exe'

def process_image(image_path):
    filename = os.path.basename(image_path)
    plate_text = "" 

    try:
        img = cv2.imread(image_path)
        img = imutils.resize(img, width = 600)
        if img is None:
            return (filename, "ERROR: Could not read image")
        
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # reduce noise
        bfilter = cv2.bilateralFilter(gray, 11, 17, 17)

        # detect edges
        edged = cv2.Canny(bfilter, 30, 200)

        # contour detection
        keypoints = cv2.findContours(edged.copy(), cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
        contours = imutils.grab_contours(keypoints)
        contours = sorted(contours, key=cv2.contourArea, reverse =  True)[:10]  # top 10 largest shapes

        # Loop through top 10 largest shapes and look for a rectangle
        location = None
        for contour in contours:
            perimeter = cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, 0.02*perimeter, True)
            if len(approx) == 4:
                location = approx
                break

        # If location is found, process
        if location is not None:
            mask = np.zeros(gray.shape, np.uint8)
            cv2.drawContours(mask, [location], 0, 255, -1)

            (x, y) = np.where(mask == 255)
            (x1, y1) = (np.min(x), np.min(y))
            (x2, y2) = (np.max(x), np.max(y))
            cropped_image = gray[x1:x2+1, y1:y2+1]

            custom_config = r'--oem 3 --psm 7 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'

            # cv2.imshow('Detected image',  cropped_image)
            # cv2.waitKey(0)
            # cv2.destroyAllWindows()

            # Convert image to string
            plate_text = pytesseract.image_to_string(cropped_image, config=custom_config)
            plate_text = "".join(e for e in plate_text if e.isalnum())
            # print(plate_text)

    except Exception as e:
        plate_text = f"ERROR: {str(e)}"   
    return (filename, plate_text.strip())

def main():

    parser = argparse.ArgumentParser(description="Parallel Car Plate Recognition")
    parser.add_argument("--kagglelink", type=str, required=True, help="Folder locadtion of images")
    parser.add_argument("--workers", type=int, required=True, help="Number of threads/processes to use")
    args = parser.parse_args()

    # Download latest dataset version

    kaggle_link = args.kagglelink
    kaggle_link = kaggle_link.split("/datasets/")[1]
    # print(kaggle_link)

    # folder_path = f"{kagglehub.dataset_download('andrewmvd/car-plate-detection')}/images"

    # https://www.kaggle.com/datasets/andrewmvd/car-plate-detection
    folder_path = f"{kagglehub.dataset_download(kaggle_link)}/images"

    if folder_path:
        print(folder_path)
    else:
        print("ERROR: Unable to open image folder")
    max_workers = args.workers

    # Validate folder
    if not os.path.isdir(folder_path):
        print(f"Error: Directory '{folder_path}' does not exist.")
        return
    
    # Gather all valid images (jpg, png, gif)
    valid_extensions = ('.jpg', '.jpeg', '.png', '.gif')
    image_paths = [
        os.path.join(folder_path, f) for f in os.listdir(folder_path)
        if f.lower().endswith(valid_extensions)
    ]   
    
    total_images = len(image_paths)
    if total_images == 0:
        print("No images found in the specified directory.")
        return
    
    print(f"Starting parallel processing of {total_images} images using {max_workers} processes...")

    start_time = time.time()
    results = []   
    plates_identified = 0

    with concurrent.futures.ProcessPoolExecutor(max_workers=max_workers) as executor:
        # Submit all image processing tasks to the process pool
        future_to_image = {executor.submit(process_image, path): path for path in image_paths}

        # Compile results as they reach completion
        for future in concurrent.futures.as_completed(future_to_image):
            filename, plate_number = future.result()
            results.append((filename, plate_number))
        
            # If string isn't null and not an error, count the # of plates identified
            if plate_number and not plate_number.startswith("ERROR"):
                plates_identified += 1

    end_time = time.time()
    total_time = round(end_time - start_time, 2)
    
    print(f"\nProcessing complete in {total_time} seconds.")

    # Output to CSV
    csv_filename = "plate_results.csv"
    with open(csv_filename, mode='w', newline='', encoding='utf-8') as csv_file:
        writer=csv.writer(csv_file)
        writer.writerow(["Filename", "Detected Plate Number"])
        writer.writerows(results)

    # Output run time stats 
    stats_filename = "processing_statistics.txt"
    with open(stats_filename, mode='w', encoding='utf-8') as stats_file:
        stats_file.write("--- Parallel Processing Statistics ---\n")
        stats_file.write(f"Number of images processed: {total_images}\n")
        stats_file.write(f"Total number of plates identified: {plates_identified}\n")
        stats_file.write(f"Total processing time: {total_time}\n")
        stats_file.write(f"Processes used: {max_workers}\n")

    print(f"Results saved to '{csv_filename}")
    print(f"Statistics saved to '{stats_filename}")
    
if __name__ == '__main__':
    main()




    