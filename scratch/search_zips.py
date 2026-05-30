import os
import zipfile
import re
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("SEARCH_ZIPS")

def search_in_zips():
    downloads_dir = "C:\\Users\\ASUS\\Downloads"
    search_patterns = [
        b"INR999888",
        b"1717758441418",
        b"rs-pay",
        b"apii/in"
    ]
    
    zip_files = [f for f in os.listdir(downloads_dir) if f.endswith('.zip')]
    logger.info(f"Found zip files: {zip_files}")
    
    for zf_name in zip_files:
        zf_path = os.path.join(downloads_dir, zf_name)
        logger.info(f"Scanning zip: {zf_name}...")
        try:
            with zipfile.ZipFile(zf_path, 'r') as zf:
                for name in zf.namelist():
                    if name.endswith(('.php', '.sql', '.txt', '.html', '.js', '.json', '.ini', '.conf')):
                        try:
                            content = zf.read(name)
                            for pattern in search_patterns:
                                if pattern in content:
                                    logger.info(f"[MATCH] Found {pattern.decode()} in {zf_name} -> {name}!")
                        except Exception as e:
                            pass
        except Exception as e:
            logger.error(f"Error reading zip {zf_name}: {e}")

if __name__ == '__main__':
    search_in_zips()
