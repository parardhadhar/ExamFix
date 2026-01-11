import cv2
import numpy as np
from rembg import remove, new_session
from PIL import Image, ImageDraw, ImageFont
import io

# Use a human-focused model so side-angle and partial-body photos
# are segmented more reliably than with the generic model.
_rembg_session = new_session("u2net_human_seg")

def process_image(image_bytes, target_exam, mode="photo", name_text=None, date_text=None):
    
    # --- PRESETS ---
    presets = {
        # Photo Presets
        "jee": {"w": 413, "h": 531, "min_kb": 10, "max_kb": 200, "face_percent": 0.80},
        "neet": {"w": 413, "h": 531, "min_kb": 10, "max_kb": 200, "face_percent": 0.80},
        "upsc": {"w": 350, "h": 350, "min_kb": 20, "max_kb": 300, "face_percent": 0.70},
        "ssc": {"w": 413, "h": 531, "min_kb": 20, "max_kb": 50, "face_percent": 0.75},
        "gate": {"w": 413, "h": 531, "min_kb": 5, "max_kb": 200, "face_percent": 0.75},
        "passport": {"w": 600, "h": 600, "min_kb": 50, "max_kb": 1000, "face_percent": 0.70},
        "visa_us": {"w": 600, "h": 600, "min_kb": 50, "max_kb": 240, "face_percent": 0.60},
        
        # Signature Presets
        "sig_ssc": {"w": 280, "h": 120, "min_kb": 10, "max_kb": 20},
        "sig_jee": {"w": 256, "h": 128, "min_kb": 4, "max_kb": 30},
        "sig_upsc": {"w": 350, "h": 150, "min_kb": 10, "max_kb": 20},
        "sig_standard": {"w": 300, "h": 150, "min_kb": 10, "max_kb": 50}
    }

    if mode == "signature":
        key = f"sig_{target_exam}"
        rules = presets.get(key, presets["sig_standard"])
    else:
        rules = presets.get(target_exam, presets["passport"])

    # Load Image
    input_image = Image.open(io.BytesIO(image_bytes)).convert("RGB")

    # ==========================
    # MODE 1: PHOTO PROCESSING
    # ==========================
    if mode == "photo":
        # A. Remove Background (Get RGBA)
        # Use a human segmentation model so even side-angle or
        # partial-body photos keep the person and drop background.
        nobg_image = remove(input_image, session=_rembg_session)

        # B. Smart Crop Strategy
        # Convert to numpy for analysis
        img_np = np.array(nobg_image)

        # 1. Try Face Detection (best for centering on the head)
        gray = cv2.cvtColor(img_np, cv2.COLOR_RGBA2GRAY)
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        faces = face_cascade.detectMultiScale(gray, 1.1, 4)

        # 2. Always compute body/subject bounding box from alpha mask
        alpha = img_np[:, :, 3]
        coords = cv2.findNonZero(alpha)

        if coords is not None:
            bx, by, bw, bh = cv2.boundingRect(coords)
            # Bias center slightly towards the top of the body box
            body_cx = bx + bw // 2
            body_cy = by + int(bh * 0.35)
        else:
            # If rembg failed badly, fall back to full image center
            w_img, h_img = nobg_image.size
            bx, by, bw, bh = 0, 0, w_img, h_img
            body_cx = w_img // 2
            body_cy = h_img // 2

        # 3. Decide final crop center
        cx, cy = body_cx, body_cy
        if len(faces) > 0:
            fx, fy, fw, fh = max(faces, key=lambda b: b[2] * b[3])
            cx = fx + fw // 2
            cy = fy + fh // 2

        # 4. Decide crop size based on subject box and exam aspect ratio
        target_ratio = rules["w"] / rules["h"]

        # Start from body height, enlarge a bit to include shoulders and hair
        crop_h = int(bh * 1.3)
        crop_w = int(crop_h * target_ratio)

        # Ensure width covers the subject with some side padding
        min_crop_w = int(bw * 1.2)
        if crop_w < min_crop_w:
            crop_w = min_crop_w
            crop_h = int(crop_w / target_ratio)

        # Apply crop within image bounds
        w_img, h_img = nobg_image.size
        x1 = max(int(cx - crop_w // 2), 0)
        y1 = max(int(cy - crop_h // 2), 0)
        x2 = min(int(cx + crop_w // 2), w_img)
        y2 = min(int(cy + crop_h // 2), h_img)

        cropped = nobg_image.crop((x1, y1, x2, y2))

        # Paste onto White Background (Critical step after cropping)
        new_img = Image.new("RGBA", cropped.size, "WHITE")
        new_img.paste(cropped, (0, 0), cropped)
        final_img = new_img.convert("RGB")

        # Resize
        final_img = final_img.resize((rules["w"], rules["h"]), Image.Resampling.LANCZOS)

        # C. Add Date/Name Stamp
        if name_text or date_text:
            draw = ImageDraw.Draw(final_img)
            w, h = final_img.size
            rect_h = int(h * 0.15)
            draw.rectangle([(0, h - rect_h), (w, h)], fill="white", outline="black")
            
            try:
                font_size = int(rect_h * 0.4)
                font = ImageFont.truetype("arial.ttf", font_size)
            except:
                font = ImageFont.load_default()
            
            full_text = ""
            if name_text: full_text += name_text.upper()
            if name_text and date_text: full_text += " | "
            if date_text: full_text += f"DOP: {date_text}"
            
            try:
                text_bbox = draw.textbbox((0, 0), full_text, font=font)
                text_w = text_bbox[2] - text_bbox[0]
            except:
                text_w = draw.textlength(full_text, font=font)
                
            text_x = (w - text_w) / 2
            text_y = h - rect_h + (rect_h - font_size)/2.5 # Approximate vertical center
            
            draw.text((text_x, text_y), full_text, fill="black", font=font)

    # ==========================
    # MODE 2: SIGNATURE PROCESSING
    # ==========================
    else: 
        img_np = np.array(input_image)
        gray = cv2.cvtColor(img_np, cv2.COLOR_RGB2GRAY)

        # Convert to clean black-ink-on-white-background
        binary = cv2.adaptiveThreshold(
            gray,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            11,
            2,
        )
        kernel = np.ones((1, 1), np.uint8)
        cleaned = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)

        # Detect actual ink region (non-white pixels) and crop tightly
        # Invert so ink becomes non-zero for findNonZero
        inv = 255 - cleaned
        coords = cv2.findNonZero(inv)

        if coords is not None:
            x, y, w_box, h_box = cv2.boundingRect(coords)
            pad = max(4, int(0.15 * max(w_box, h_box)))

            x1 = max(x - pad, 0)
            y1 = max(y - pad, 0)
            x2 = min(x + w_box + pad, cleaned.shape[1])
            y2 = min(y + h_box + pad, cleaned.shape[0])

            cropped_sig = cleaned[y1:y2, x1:x2]
        else:
            # Fallback: use the whole image if nothing detected
            cropped_sig = cleaned

        final_img = Image.fromarray(cropped_sig)
        final_img = final_img.resize((rules["w"], rules["h"]), Image.Resampling.LANCZOS)

    # ==========================
    # FINAL COMPRESSION LOOP
    # ==========================
    quality = 95
    output_io = io.BytesIO()
    
    while quality > 5:
        output_io.seek(0)
        output_io.truncate(0)
        final_img.save(output_io, format="JPEG", quality=quality)
        size_kb = output_io.tell() / 1024
        
        if size_kb <= rules["max_kb"]:
            break
        quality -= 5
        
    return output_io.getvalue()