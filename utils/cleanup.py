import os

def delete_file(path):
    if path and os.path.exists(path):
        os.remove(path)