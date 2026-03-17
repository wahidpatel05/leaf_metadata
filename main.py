import os
import random
from PIL import Image
import piexif
import datetime

# Input & Output folders
input_folder = "input_images"
output_folder = "output_images"
log_file = "metadata_log.csv"

os.makedirs(output_folder, exist_ok=True)

# Maharashtra bounding box
LAT_MIN, LAT_MAX = 15.5, 22.0
LON_MIN, LON_MAX = 72.5, 80.5

# Convert decimal → EXIF format
def to_deg(value):
    deg = int(value)
    min_float = abs(value - deg) * 60
    minute = int(min_float)
    sec = int((min_float - minute) * 60 * 100)
    return [(abs(deg), 1), (minute, 1), (sec, 100)]

# Create CSV file with header (only once)
if not os.path.exists(log_file):
    with open(log_file, "w") as f:
        f.write("filename,latitude,longitude,timestamp\n")

# Process images
for filename in os.listdir(input_folder):
    if filename.lower().endswith((".jpg", ".jpeg")):

        input_path = os.path.join(input_folder, filename)
        output_path = os.path.join(output_folder, filename)

        # Generate coordinates
        lat = random.uniform(LAT_MIN, LAT_MAX)
        lon = random.uniform(LON_MIN, LON_MAX)

        lat_ref = 'N' if lat >= 0 else 'S'
        lon_ref = 'E' if lon >= 0 else 'W'

        timestamp = datetime.datetime.now().strftime("%Y:%m:%d %H:%M:%S")

        # GPS metadata
        gps_ifd = {
            piexif.GPSIFD.GPSLatitudeRef: lat_ref,
            piexif.GPSIFD.GPSLatitude: to_deg(lat),
            piexif.GPSIFD.GPSLongitudeRef: lon_ref,
            piexif.GPSIFD.GPSLongitude: to_deg(lon),
        }

        # Basic metadata
        zeroth_ifd = {
            piexif.ImageIFD.Make: u"Drone Simulator",
            piexif.ImageIFD.Software: u"Wahid Geo Tagger",
            piexif.ImageIFD.DateTime: timestamp
        }

        exif_dict = {"0th": zeroth_ifd, "GPS": gps_ifd}
        exif_bytes = piexif.dump(exif_dict)

        # Save image
        img = Image.open(input_path)
        img.save(output_path, exif=exif_bytes)

        # Save to CSV
        with open(log_file, "a") as f:
            f.write(f"{filename},{lat:.6f},{lon:.6f},{timestamp}\n")

        print(f"{filename} → Lat: {lat:.5f}, Lon: {lon:.5f}")

print("\n✅ Done! Images tagged + coordinates saved in metadata_log.csv")