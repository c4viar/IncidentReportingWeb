import cv2
import requests
import time

# URL of your local server
SERVER_URL = 'http://127.0.0.1:5000/upload'

cap = cv2.VideoCapture(0)

print("📷 Camera Active. Press 's' to send alert, 'q' to quit.")

while True:
    ret, frame = cap.read()
    if not ret: break

    cv2.imshow('Water Safety Cam', frame)
    key = cv2.waitKey(1)

    if key == ord('s'):
        # 1. Encode image to send over network
        _, img_encoded = cv2.imencode('.jpg', frame)
        
        # 2. Send to Server
        try:
            files = {'image': ('detection.jpg', img_encoded.tobytes(), 'image/jpeg')}
            response = requests.post(SERVER_URL, files=files)
            print(f"📡 Upload Status: {response.status_code}")
        except Exception as e:
            print(f"❌ Error sending to server: {e}")
            
    elif key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()