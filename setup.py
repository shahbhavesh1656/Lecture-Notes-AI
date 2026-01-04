import os
import sys
import subprocess
import venv
import shutil

REQUIREMENTS = """
flask
flask-cors
pydub
nltk
spacy
torch
torchaudio
transformers
"""

def print_header(title):
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60 + "\n")

def check_python():
    print_header("Checking Python Version")
    print(f"✓ Python {sys.version.split()[0]} detected")
    return True


def check_ffmpeg():
    print_header("Checking FFmpeg")
    try:
        subprocess.check_output(["ffmpeg", "-version"])
        print("✓ FFmpeg is installed")
        return True
    except Exception:
        print("❌ FFmpeg not found. Please install FFmpeg first.")
        return False


def create_structure():
    print_header("Creating Directory Structure")

    folders = [
        "backend",
        "backend/models",
        "backend/services",
        "backend/uploads",
        "frontend"
    ]

    files = [
        "backend/models/__init__.py",
        "backend/services/__init__.py",
    ]

    for f in folders:
        os.makedirs(f, exist_ok=True)
        print(f"✓ Created: {f}")

    for f in files:
        open(f, "w").close()
        print(f"✓ Created: {f}")

    return True


def create_requirements():
    print_header("Creating requirements.txt")

    with open("requirements.txt", "w", encoding="utf-8") as f:
        f.write(REQUIREMENTS.strip())

    print("✓ requirements.txt created")
    return True


def create_placeholders():
    print_header("Creating Placeholder Python Files")

    open("backend/app.py","w",encoding="utf-8").write("""from flask import Flask
app = Flask(__name__)

@app.route('/')
def home():
    return {'status':'Backend Running'}

if __name__ == '__main__':
    app.run(debug=True)
""")

    open("backend/models/database.py","w").close()
    open("backend/models/schemas.py","w").close()
    open("backend/services/audio_processor.py","w").close()
    open("backend/services/nlp_processor.py","w").close()
    open("backend/services/quiz_generator.py","w").close()
    open("backend/services/flashcard_generator.py","w").close()

    print("✓ Placeholder files created")
    return True


def create_venv():
    print_header("Creating Virtual Environment")

    venv_path = os.path.join("backend","venv")

    if not os.path.exists(venv_path):
        venv.EnvBuilder(with_pip=True).create(venv_path)
        print("✓ Virtual environment created")
    else:
        print("Virtual environment already exists")

    return True


def install_requirements():
    print_header("Installing Python Dependencies")

    venv_python = os.path.join("backend","venv","Scripts","python.exe")

    subprocess.check_call([venv_python,"-m","pip","install","--upgrade","pip"])
    subprocess.check_call([venv_python,"-m","pip","install","-r","requirements.txt"])

    print("✓ Python dependencies installed")
    return True


def download_models():
    print_header("Downloading AI Models")

    venv_python = os.path.join("backend","venv","Scripts","python.exe")

    print("Downloading NLTK data...")
    subprocess.check_call([venv_python,"-m","nltk.downloader","punkt"])

    try:
        print("Downloading spaCy model...")
        subprocess.check_call([venv_python,"-m","spacy","download","en_core_web_sm"])
    except:
        print("⚠ spaCy model download skipped (will install on first run)")

    print("✓ Model downloads complete")
    return True


def create_run_scripts():
    print_header("Creating Run Scripts")

    backend_script = os.path.join("backend","run_backend.bat")
    frontend_script = os.path.join("frontend","run_frontend.bat")

    with open(backend_script,"w",encoding="utf-8") as f:
        f.write("@echo off\n")
        f.write("cd %~dp0\n")
        f.write("cd backend\n")
        f.write("call venv\\Scripts\\activate\n")
        f.write("python app.py\n")
        f.write("pause\n")

    with open(frontend_script,"w",encoding="utf-8") as f:
        f.write("@echo off\n")
        f.write("echo NOTE: Add your frontend here.\n")
        f.write("pause\n")

    print(f"✓ Created: {backend_script}")
    print(f"✓ Created: {frontend_script}")

    return True


def main():
    steps = [
        check_python,
        check_ffmpeg,
        create_structure,
        create_requirements,
        create_placeholders,
        create_venv,
        install_requirements,
        download_models,
        create_run_scripts
    ]

    for step in steps:
        ok = step()
        if not ok:
            print("\n❌ Setup stopped due to an error.\n")
            return False

    print("\n🎉 Setup completed successfully!\n")
    return True


if __name__ == "__main__":
    main()
