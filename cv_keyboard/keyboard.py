# cv_keyboard/keyboard.py
# BhashaMaa - Vision-Based Devanagari Keyboard
# Uses MediaPipe hand tracking + PIL for Hindi text rendering

import cv2
import mediapipe as mp
import time
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# ─── Font ───
FONT_PATH = "fonts/hindi.ttf"
try:
    font_large = ImageFont.truetype(FONT_PATH, 28)
    font_medium = ImageFont.truetype(FONT_PATH, 22)
    font_small = ImageFont.truetype(FONT_PATH, 22)
    font_display = ImageFont.truetype(FONT_PATH, 36)
    print("✅ Hindi font loaded.")
except:
    print("❌ Font not found at fonts/hindi.ttf")
    font_large = ImageFont.load_default()
    font_medium = font_large
    font_small = font_large
    font_display = font_large

# ─── Devanagari Keys Layout ───
KEYS = [
    ['अ', 'आ', 'इ', 'ई', 'उ', 'ऊ', 'ए', 'ऐ', 'ओ', 'औ'],
    ['क', 'ख', 'ग', 'घ', 'च', 'छ', 'ज', 'झ', 'ट', 'ठ'],
    ['ड', 'ढ', 'त', 'थ', 'द', 'ध', 'न', 'प', 'फ', 'ब'],
    ['भ', 'म', 'य', 'र', 'ल', 'व', 'श', 'ष', 'स', 'ह'],
    ['ा', 'ि', 'ी', 'ु', 'ू', 'े', 'ै', 'ो', 'ौ', '्'],
    ['SPACE', 'BACK', 'CLEAR', 'ENTER']
]

KEY_W = 62
KEY_H = 52
PADDING = 5
START_X = 15
START_Y = 240

HOVER_TIME = 1.5

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils


def get_key_rect(row, col):
    if row == 5:
        special_widths = [130, 110, 100, 100]
        x = START_X
        for i in range(col):
            x += special_widths[i] + PADDING
        w = special_widths[col]
        y = START_Y + row * (KEY_H + PADDING)
        return x, y, w, KEY_H
    x = START_X + col * (KEY_W + PADDING)
    y = START_Y + row * (KEY_H + PADDING)
    return x, y, KEY_W, KEY_H


def put_hindi_text(frame, text, position, font, color=(255, 153, 51)):
    img_pil = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(img_pil)
    draw.text(position, text, font=font, fill=color)
    return cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)


def draw_keyboard(frame, hover_key, typed_text, prompt=None):
    h, w = frame.shape[:2]

    # ─── Text display area ───
    cv2.rectangle(frame, (15, 15), (w - 15, 95), (10, 16, 28), -1)
    cv2.rectangle(frame, (15, 15), (w - 15, 95), (255, 153, 51), 2)

    # Target word (PIL for Hindi)
    if prompt:
        # English meaning only. The Hindi answer is never drawn, so the student has to recall it.
        # (hindi.ttf has no Latin letters, so the English text is drawn with OpenCV's own font.)
        cv2.putText(frame, "Type in Hindi:", (22, 32),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55,
                    (150, 170, 200), 1, cv2.LINE_AA)
        cv2.putText(frame, prompt, (190, 34),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8,
                    (255, 255, 255), 2, cv2.LINE_AA)

    # Typed text (PIL for Hindi)
    display = typed_text if typed_text else "..."
    color = (255, 153, 51) if typed_text else (80, 100, 130)
    frame = put_hindi_text(frame, display[-20:], (22, 48), font_display, color)

    # ─── Tips bar ───
    cv2.rectangle(frame, (15, 100), (w - 15, 235), (8, 12, 20), -1)
    cv2.rectangle(frame, (15, 100), (w - 15, 235), (30, 45, 70), 1)

    tips = [
        "TIP 1: Keep hand near chin and use INDEX finger only",
        "TIP 2: Hold finger on key for 1.5s to select it",
        "TIP 3: Remove hand after each letter for accuracy",
        "TIP 4: Physical keyboard Backspace & Enter work too",
        "TIP 5: Orange dot = tracking | Grey dot = wrong pose",
    ]
    for i, tip in enumerate(tips):
        cv2.putText(frame, tip, (22, 118 + i * 23),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.40,
                    (100, 130, 170), 1, cv2.LINE_AA)

    # ─── Draw keys ───
    for row_idx, row in enumerate(KEYS):
        for col_idx, key in enumerate(row):
            x, y, kw, kh = get_key_rect(row_idx, col_idx)
            is_hover = hover_key == (row_idx, col_idx)

            bg_color = (255, 153, 51) if is_hover else (12, 18, 35)
            cv2.rectangle(frame, (x, y), (x + kw, y + kh), bg_color, -1)

            border_color = (255, 153, 51) if is_hover else (35, 50, 75)
            cv2.rectangle(frame, (x, y), (x + kw, y + kh), border_color, 1)

            text_color = (0, 0, 0) if is_hover else (200, 215, 235)

            if len(key) <= 2:
                bbox = font_large.getbbox(key)
                tw = bbox[2] - bbox[0]
                th = bbox[3] - bbox[1]
                tx = x + (kw - tw) // 2
                ty = y + (kh - th) // 2 - 4
                frame = put_hindi_text(frame, key, (tx, ty), font_large, text_color)
            else:
                cv2.putText(frame, key, (x + 8, y + kh // 2 + 5),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.45,
                            text_color, 1, cv2.LINE_AA)

    # ─── Footer ───
    cv2.putText(frame, "BhashaMaa CV Keyboard | Press Q to quit",
                (15, h - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.40,
                (50, 70, 100), 1, cv2.LINE_AA)

    return frame


def get_hovered_key(finger_x, finger_y):
    for row_idx, row in enumerate(KEYS):
        for col_idx, key in enumerate(row):
            x, y, kw, kh = get_key_rect(row_idx, col_idx)
            if x <= finger_x <= x + kw and y <= finger_y <= y + kh:
                return (row_idx, col_idx)
    return None


def run_keyboard(target_word=None, prompt=None):
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 900)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1200)

    hands = mp_hands.Hands(
        max_num_hands=1,
        min_detection_confidence=0.75,
        min_tracking_confidence=0.75
    )

    typed_text = ""
    hover_key = None
    hover_start = None

    print("✅ BhashaMaa CV Keyboard ready!")
    print("👆 Point index finger at a key")
    print("⏱ Hold 1.5 seconds to select")
    print("⌨ Backspace / Enter keys also work")
    print("Press Q to quit")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        frame = cv2.resize(frame, (900 , 700))
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb)

        current_hover = None

        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                mp_draw.draw_landmarks(
                    frame, hand_landmarks,
                    mp_hands.HAND_CONNECTIONS,
                    mp_draw.DrawingSpec(color=(255, 153, 51), thickness=2),
                    mp_draw.DrawingSpec(color=(255, 200, 100), thickness=1)
                )

                h, w = frame.shape[:2]
                lm = hand_landmarks.landmark

                index_up = lm[8].y < lm[6].y
                middle_down = lm[12].y > lm[10].y
                ring_down = lm[16].y > lm[14].y
                pinky_down = lm[20].y > lm[18].y

                if index_up and middle_down and ring_down and pinky_down:
                    fx = int(lm[8].x * w)
                    fy = int(lm[8].y * h)
                    cv2.circle(frame, (fx, fy), 10, (255, 153, 51), -1)
                    cv2.circle(frame, (fx, fy), 13, (255, 200, 100), 2)
                    current_hover = get_hovered_key(fx, fy)
                else:
                    fx = int(lm[8].x * w)
                    fy = int(lm[8].y * h)
                    cv2.circle(frame, (fx, fy), 10, (100, 100, 100), -1)

        if current_hover != hover_key:
            hover_key = current_hover
            hover_start = time.time() if current_hover else None

        if hover_key and hover_start:
            elapsed = time.time() - hover_start

            if elapsed > 0.15:
                x, y, kw, kh = get_key_rect(hover_key[0], hover_key[1])
                cx, cy = x + kw // 2, y + kh // 2
                progress = min(elapsed / HOVER_TIME, 1.0)
                angle = int(360 * progress)
                cv2.ellipse(frame, (cx, cy), (18, 18), -90, 0, angle,
                            (255, 255, 255), 2)

            if elapsed >= HOVER_TIME:
                row_idx, col_idx = hover_key
                key = KEYS[row_idx][col_idx]

                if key == 'SPACE':
                    typed_text += ' '
                elif key == 'BACK':
                    typed_text = typed_text[:-1]
                elif key == 'CLEAR':
                    typed_text = ''
                elif key == 'ENTER':
                    print(f"✅ Submitted: {typed_text}")
                    break
                else:
                    typed_text += key

                hover_start = time.time() + 1.2

        frame = draw_keyboard(frame, hover_key, typed_text, prompt)

        cv2.imshow("BhashaMaa - Devanagari Keyboard", frame)

        key_pressed = cv2.waitKey(1) & 0xFF
        if key_pressed == ord('q'):
            break
        elif key_pressed == 8:
            typed_text = typed_text[:-1]
        elif key_pressed == 13:
            print(f"✅ Submitted: {typed_text}")
            break

    cap.release()
    cv2.destroyAllWindows()
    return typed_text


if __name__ == "__main__":
    result = run_keyboard(target_word="नमस्ते")
    print(f"You typed: {result}")