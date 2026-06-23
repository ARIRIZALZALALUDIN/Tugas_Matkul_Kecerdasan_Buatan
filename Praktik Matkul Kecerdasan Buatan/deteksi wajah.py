import cv2
from datetime import datetime
import time
import os

# Buat folder log & screenshots jika belum ada
os.makedirs("screenshots", exist_ok=True)

# Load model deteksi wajah dan mata dari OpenCV
# face_cascade = cv2.get_frontal_face_detector() 
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')

cap = cv2.VideoCapture(0)

# Timer untuk deteksi
face_missing_start = None
not_focus_start = None

while True:
    ret, frame = cap.read()
    if not ret:
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)
    
    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    status_text = "Fokus"

    # 1. Deteksi lebih dari satu wajah
    if len(faces) > 1:
        msg = f"[{now}] Lebih dari satu wajah terdeteksi!"
        print(msg)
        with open("cheating_log.txt", "a") as log:
            log.write(msg + "\n")
        cv2.imwrite(f"screenshots/cheating_{datetime.now().strftime('%H%M%S')}.jpg", frame)

    # 2. Deteksi wajah menghilang
    if len(faces) == 0:
        if face_missing_start is None:
            face_missing_start = time.time()
        elif time.time() - face_missing_start > 3:
            msg = f"[{now}] Wajah tidak terlihat lebih dari 3 detik!"
            print(msg)
            with open("cheating_log.txt", "a") as log:
                log.write(msg + "\n")
            cv2.imwrite(f"screenshots/missing_{datetime.now().strftime('%H%M%S')}.jpg", frame)
            face_missing_start = None # reset setelah log
    else:
        face_missing_start = None # reset jika wajah terlihat kembali

        # 3. Pengecekan Fokus (Fitur Tambahan)
        for (x, y, w, h) in faces:
            roi_gray = gray[y:y+h, x:x+w]
            roi_color = frame[y:y+h, x:x+w]
            
            # Deteksi mata di dalam area wajah
            eyes = eye_cascade.detectMultiScale(roi_gray, scaleFactor=1.1, minNeighbors=10, minSize=(30, 30))
            
            # Jika wajah ada tetapi mata tidak terdeteksi (menoleh/pejam)
            if len(eyes) < 2:
                status_text = "Tidak Fokus / Menoleh"
                if not_focus_start is None:
                    not_focus_start = time.time()
                elif time.time() - not_focus_start > 2: # Jika tidak fokus > 2 detik
                    msg = f"[{now}] Peserta terindikasi TIDAK FOKUS ke layar!"
                    print(msg)
                    with open("cheating_log.txt", "a") as log:
                        log.write(msg + "\n")
                    cv2.imwrite(f"screenshots/not_focus_{datetime.now().strftime('%H%M%S')}.jpg", frame)
                    not_focus_start = None
            else:
                not_focus_start = None

            # Tampilkan kotak wajah
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
            
            # Tampilkan kotak mata (opsional untuk verifikasi)
            for (ex, ey, ew, eh) in eyes:
                cv2.rectangle(roi_color, (ex, ey), (ex+ew, ey+eh), (255, 0, 0), 1)

    # Tampilkan info di layar
    cv2.putText(frame, f"Detected Faces: {len(faces)}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
    cv2.putText(frame, f"Status: {status_text}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255) if status_text != "Fokus" else (0, 255, 0), 2)
    
    cv2.imshow("Ujian Online - Deteksi Kecurangan", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()