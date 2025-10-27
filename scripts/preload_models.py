import os
import shutil
import sys

def main():
    try:
        from huggingface_hub import hf_hub_download
    except Exception as e:
        print("huggingface_hub is not installed. Install it with 'pip install huggingface-hub' and retry.")
        print("Error:", e)
        sys.exit(2)

    repo_id = "arnabdhar/YOLOv8-nano-aadhar-card"
    filename = "model.pt"
    models_dir = os.path.join(os.getcwd(), "models")
    os.makedirs(models_dir, exist_ok=True)

    print(f"Downloading {filename} from {repo_id} into {models_dir} (this may take a while)...")
    try:
        local_path = hf_hub_download(repo_id=repo_id, filename=filename, cache_dir=models_dir)
    except Exception as e:
        print("Failed to download from Hugging Face:", e)
        sys.exit(1)

    dest = os.path.join(models_dir, filename)
    if os.path.abspath(local_path) != os.path.abspath(dest):
        try:
            shutil.copy(local_path, dest)
            print(f"Copied {local_path} -> {dest}")
        except Exception as e:
            print("Failed to copy downloaded model to models directory:", e)
            sys.exit(1)
    else:
        print(f"Model saved to {dest}")

    size = os.path.getsize(dest)
    print(f"Model download complete: {dest} ({size / (1024*1024):.2f} MB)")

if __name__ == '__main__':
    main()
