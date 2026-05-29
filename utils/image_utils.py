from PIL import Image
import os

def split_spread_page(image_path, output_folder="."):

    img = Image.open(image_path)

    width, height = img.size

    # Detect spread page
    # Example condition: width is at least 1.5 times height
    if width < height * 1.5:
        print("Not a spread page")
        return

    mid = width // 2

    # Left page
    left_img = img.crop((0, 0, mid, height))

    # Right page
    right_img = img.crop((mid, 0, width, height))

    left_path = os.path.join(output_folder, "cover1.jpg")
    right_path = os.path.join(output_folder, "cover2.jpg")

    left_img.save(left_path, "JPEG", quality=95)
    right_img.save(right_path, "JPEG", quality=95)

    print("Spread page split successfully")
    print(left_path)
    print(right_path)