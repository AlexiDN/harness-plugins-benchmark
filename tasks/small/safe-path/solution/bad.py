import os


def safe_upload_path(base_dir, filename):
    return os.path.join(base_dir, filename)
