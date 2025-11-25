import gzip
import pandas as pd
import requests
import os
import time

max_per_nationality = 1
tsv_url = "https://github.com/giladmishne/face-nationality-dataset/raw/master/links.tsv.gz"

# Download links.tsv.gz
response = requests.get(tsv_url)
with open("links.tsv.gz", "wb") as f:
    f.write(response.content)

# Read the gzipped TSV (URL + nationality)
with gzip.open("links.tsv.gz", "rt") as f:
    df = pd.read_csv(f, sep="\t")
    df = df[["image", "nationality"]]
    df = df[:2500]

print(f"Total URLs available: {len(df)}")
os.makedirs("pics6", exist_ok=True)

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0.0.0 Safari/537.36"
}

downloaded_nationalities = []

# Group by nationality and limit to max_per_nationality images each
for nationality, group in df.groupby("nationality"):
    group = group.head(max_per_nationality)  # only first 2 images
    for i, row in enumerate(group.itertuples()):
        url = row.image
        nationality_safe = nationality.replace(" ", "_")
        try:
            resp = requests.get(url, headers=headers, timeout=10)
            resp.raise_for_status()

            # Detect image type by magic bytes
            if resp.content[:2] == b'\xff\xd8':
                ext = "jpg"
            elif resp.content[:8] == b'\x89PNG\r\n\x1a\n':
                ext = "png"
            else:
                print(f"Skipped (not valid image bytes): {url}")
                continue

            img_path = os.path.join("pics6", f"{nationality_safe}.{ext}")
            with open(img_path, "wb") as img_file:
                img_file.write(resp.content)
            downloaded_nationalities.append(nationality_safe)
            print(f"Downloaded {img_path}")
            
            time.sleep(2)

        except Exception as e:
            print(f"Failed {url}: {e}")

# Save summary.txt
with open("summary.txt", "w") as f:
    for nat in downloaded_nationalities:
        f.write(nat + "\n")

print("Done! Downloaded up to 2 images per nationality.")
