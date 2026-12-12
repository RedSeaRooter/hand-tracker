from pathlib import Path
import shutil
import sys

target = Path("main.py")
if not target.exists():
    print("ERROR: Run this script inside your cloned python-handtrack project folder.")
    sys.exit(1)

source = target.read_text(encoding="utf-8")
if "countdown_end" in source and "RETROLENS_" in source:
    print("Countdown appears to already be installed.")
    sys.exit(0)

backup = target.with_name("main.py.backup")
shutil.copy2(target, backup)

needle = "gesture_triggered = False"
if needle not in source:
    print("ERROR: Expected gesture state not found. No changes made.")
    sys.exit(1)
source = source.replace(needle, needle + "\ncountdown_end = None\npinch_triggered = False", 1)

needle = "            ix, iy = int(index.x * w), int(index.y * h)"
insert = needle + """
            # Thumb-index pinch starts a 3-second photo countdown.
            pinch_distance = math.hypot(tx - ix, ty - iy)
            if pinch_distance < 35 and not pinch_triggered and countdown_end is None:
                countdown_end = time.time() + 3
                pinch_triggered = True
            elif pinch_distance >= 35:
                pinch_triggered = False
"""
if needle not in source:
    print("ERROR: Expected hand landmark code not found. Restoring backup.")
    shutil.copy2(backup, target)
    sys.exit(1)
source = source.replace(needle, insert, 1)

needle = "    cv2.imshow('RETROLENS Pake Python', img)"
insert = """    # Countdown overlay and automatic full-frame photo capture.
    if countdown_end is not None:
        remaining = countdown_end - time.time()
        if remaining > 0:
            number = str(int(remaining) + 1)
            cv2.putText(img, number, (w // 2 - 45, h // 2),
                        cv2.FONT_HERSHEY_SIMPLEX, 4,
                        (0, 255, 255), 8, cv2.LINE_AA)
        else:
            filename = time.strftime("RETROLENS_%Y%m%d_%H%M%S.jpg")
            cv2.imwrite(filename, img)
            print(f"Photo saved: {filename}")
            countdown_end = None

    cv2.imshow('RETROLENS Pake Python', img)"""
if needle not in source:
    print("ERROR: Camera display line not found. Restoring backup.")
    shutil.copy2(backup, target)
    sys.exit(1)
source = source.replace(needle, insert, 1)

needle = "    if key == ord('q'):"
insert = """    if key == ord('s') and countdown_end is None:
        countdown_end = time.time() + 3

    if key == ord('q'):"""
if needle not in source:
    print("ERROR: Quit-key section not found. Restoring backup.")
    shutil.copy2(backup, target)
    sys.exit(1)
source = source.replace(needle, insert, 1)

target.write_text(source, encoding="utf-8")
print("Countdown added. Pinch thumb + index, or press S.")
print("Backup saved as main.py.backup")
