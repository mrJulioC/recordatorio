from plyer import filechooser, camera
import mimetypes

def pick_image_or_file():
    try:
        paths = filechooser.open_file(title="Seleccionar archivo")
    except Exception:
        paths = None
    if not paths: return None, None, None
    path = paths[0]
    mime = mimetypes.guess_type(path)[0] or "application/octet-stream"
    try:
        with open(path, "rb") as f:
            return f.read(), path.split("/")[-1], mime
    except Exception:
        return None, None, None

def take_photo_and_bytes():
    tmp = "captura.jpg"
    try:
        camera.take_picture(filename=tmp)
        with open(tmp, "rb") as f:
            return f.read(), "captura.jpg", "image/jpeg"
    except Exception:
        return None, None, None
