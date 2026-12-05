# cv_keyboard/keyboard_api.py
# Called by API — prints RESULT: at end
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cv_keyboard.keyboard import run_keyboard

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else ""
    prompt = sys.argv[2] if len(sys.argv) > 2 else ""
    result = run_keyboard(target_word=target, prompt=prompt)
    print(f"RESULT:{result}")