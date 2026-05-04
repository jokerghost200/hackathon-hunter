"""
Cloudinary Configuration for Document Storage
With local fallback if Cloudinary fails
"""

import cloudinary
import cloudinary.uploader
import cloudinary.api
from typing import Optional, Dict, Any
import os
import shutil
from datetime import datetime

# Cloudinary credentials (from user)
# NOTE: Verify these are correct - CloudName must match API key's account
CLOUDINARY_CLOUD_NAME = "doqqaqpng"  # User should provide actual cloud name
CLOUDINARY_API_KEY = "421325189543422"
CLOUDINARY_API_SECRET = "hdH-x8ol7H0XXZSTttWYQIjTTQM"

# Local uploads fallback directory
LOCAL_UPLOAD_DIR = "/home/joker/Bureau/hackathon/uploads"

# Configure Cloudinary (best effort)
try:
    cloudinary.config(
        cloud_name=CLOUDINARY_CLOUD_NAME,
        api_key=CLOUDINARY_API_KEY,
        api_secret=CLOUDINARY_API_SECRET,
        secure=True
    )
    CLOUDINARY_ENABLED = True
except Exception as e:
    print(f"[WARNING] Cloudinary config failed: {e}")
    CLOUDINARY_ENABLED = False
    # Ensure local upload directory exists
    os.makedirs(LOCAL_UPLOAD_DIR, exist_ok=True)

# Upload options
MAX_FILE_SIZE_MB = 10
ALLOWED_EXTENSIONS = {
    'image': ['jpg', 'jpeg', 'png', 'gif', 'webp'],
    'document': ['pdf', 'doc', 'docx']
}

def upload_document(file_path: str, folder: str = "finai/documents") -> Dict[str, Any]:
    """
    Upload a document to Cloudinary, with local fallback
    Returns: dict with success, url, public_id, etc.
    """
    if CLOUDINARY_ENABLED:
        try:
            result = cloudinary.uploader.upload(
                file_path,
                folder=folder,
                resource_type="auto",
                overwrite=False,
                unique_filename=True
            )
            return {
                "success": True,
                "public_id": result.get("public_id"),
                "url": result.get("secure_url"),
                "format": result.get("format"),
                "size": result.get("bytes", 0),
                "width": result.get("width"),
                "height": result.get("height"),
                "original_filename": result.get("original_filename"),
                "storage": "cloudinary"
            }
        except cloudinary.exceptions.Error as e:
            print(f"[WARNING] Cloudinary upload failed: {e}, falling back to local")
            # Fall through to local upload

    # Local file storage fallback
    return upload_local(file_path, folder)

def upload_local(file_path: str, folder: str) -> Dict[str, Any]:
    """Save file locally (development/demo mode)"""
    try:
        # Create directory
        local_dir = os.path.join(LOCAL_UPLOAD_DIR, folder)
        os.makedirs(local_dir, exist_ok=True)

        # Generate unique filename
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        if isinstance(file_path, str) and os.path.exists(file_path):
            filename = os.path.basename(file_path)
            name, ext = os.path.splitext(filename)
            unique_name = f"{name}_{timestamp}{ext}"
            dest = os.path.join(local_dir, unique_name)
            shutil.copy2(file_path, dest)
        else:
            # file_path is bytes or file-like
            unique_name = f"upload_{timestamp}.bin"
            dest = os.path.join(local_dir, unique_name)
            with open(dest, 'wb') as f:
                if hasattr(file_path, 'read'):
                    f.write(file_path.read())
                else:
                    f.write(file_path)

        return {
            "success": True,
            "public_id": unique_name,
            "url": f"/uploads/{folder}/{unique_name}",  # Serve via static files
            "size": os.path.getsize(dest),
            "storage": "local"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

def delete_document(public_id: str, folder: str = None) -> bool:
    """Delete document from Cloudinary or local"""
    if CLOUDINARY_ENABLED:
        try:
            result = cloudinary.uploader.destroy(public_id)
            return result.get("result") == "ok"
        except:
            pass

    # Delete local file
    try:
        if folder:
            path = os.path.join(LOCAL_UPLOAD_DIR, folder, public_id)
        else:
            path = os.path.join(LOCAL_UPLOAD_DIR, public_id)
        if os.path.exists(path):
            os.remove(path)
            return True
    except:
        pass
    return False

def get_document_url(public_id: str, folder: str = None) -> Optional[str]:
    """Get URL for a document"""
    if CLOUDINARY_ENABLED:
        return cloudinary.utils.cloudinary_url(public_id)[0]
    else:
        if folder:
            return f"/uploads/{folder}/{public_id}"
        return f"/uploads/{public_id}"

def test_connection() -> Dict[str, Any]:
    """Test Cloudinary connection"""
    if not CLOUDINARY_ENABLED:
        return {"success": False, "error": "Cloudinary not configured, using local storage"}

    try:
        # Test ping
        result = cloudinary.api.ping()
        return {"success": True, "message": "Cloudinary connected", "result": result}
    except Exception as e:
        return {"success": False, "error": str(e), "storage": "local_fallback"}

if __name__ == "__main__":
    print("Testing Cloudinary/Local upload module...")
    result = test_connection()
    print(json.dumps(result, indent=2))

    if not result.get('success'):
        print("\n⚠️  Using LOCAL STORAGE fallback")
        print(f"Upload directory: {LOCAL_UPLOAD_DIR}")
        print("Files will be saved locally instead of Cloudinary")
