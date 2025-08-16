import cv2
from PelcoFramework import Pelco
# Настройки камеры
rtsp_url = "rtsp://admin:Zw123456789@192.168.100.64:554/Streaming/Channels/102"

cap = cv2.VideoCapture(rtsp_url)
cap.set(cv2.CAP_PROP_BUFFERSIZE, 2)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
frame_center = (320, 240)
deadzone = 50
device = Pelco("/dev/ttyUSB0")


def face_aim(dev, x, y, w, h):
    center_x, center_y = x + w / 2, y + h / 2

    dx = frame_center[0] - center_x
    dy = frame_center[1] - center_y

    if abs(dx) > deadzone or abs(dy) > deadzone:
        speed = int(min(50, max(5, abs(dx / 10 + dy / 10))))
        if dx > deadzone:
            if dy > deadzone:
                dev.left_up(speed, speed)
            elif dy < -deadzone:
                dev.left_down(speed, speed)
            else:
                dev.pan_left(speed)
        elif dx < -deadzone:
            if dy > deadzone:
                dev.right_up(speed, speed)
            elif dy < -deadzone:
                dev.right_down(speed, speed)
            else:
                dev.pan_right(speed)
        else:
            if dy > deadzone:
                dev.tilt_up(speed)
            elif dy < -deadzone:
                dev.tilt_down(speed)
    else:
        dev.stop()

face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

while True:
    ret, frame = cap.read()
    if not ret:
        print("Ошибка получения кадра")
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.05,
        minNeighbors=3,
        minSize=(40, 40),
        flags=cv2.CASCADE_SCALE_IMAGE
    )

    if len(faces) > 0:
        # Выбираем лицо с максимальной площадью
        largest = max(faces, key=lambda rect: rect[2] * rect[3])
        x, y, w, h = largest
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        face_aim(device, x, y, w, h)

    cv2.imshow('Hikvision Stream', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()