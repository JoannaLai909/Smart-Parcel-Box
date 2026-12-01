
from modules.camera import take_photo

def test_camera():
    photo_path = take_photo()
    print("Camera test successful!")
    print("Saved to:", photo_path)


if __name__ == "__main__":
    test_camera()
