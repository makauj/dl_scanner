# DL Scanner

DL Scanner is a license-scanning project for Kenyan driving licenses. It captures an image from a camera, runs OCR, extracts an ID number, and exports the result to an Excel file.

The repository contains two separate implementations:

- Desktop app: a Python/OpenCV/Tesseract workflow in the project root.
- Android app: a separate Kivy project in android_app that uses a live camera preview and offline OCR on Android.

## Features

- Camera capture for license images
- Image preprocessing to improve OCR accuracy
- OCR text extraction
- ID number parsing
- Excel export
- Windows executable packaging
- Android APK packaging

## Project Layout

- main.py: desktop entrypoint
- camera/: image capture helpers for the desktop app
- processing/: preprocessing and OCR helpers for the desktop app
- extraction/: ID parsing logic
- utils/: cleanup helpers
- android_app/: separate Kivy app for Android

## Desktop App

### Requirements

- Python 3.10 or newer
- Tesseract OCR installed locally, or a portable Tesseract folder available for packaging
- A working webcam

### Install

From the project root:

    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt

If you want to run the desktop app directly from source, Tesseract must be installed on the machine. The code checks common install locations automatically.

### Run

From the project root:

    python main.py

Use the space bar in the camera window to capture a frame. Press Esc to cancel.

The extracted ID number and OCR text are saved to output/results.xlsx.

## Build a Windows .exe

The repo includes build_exe.bat for packaging the desktop app into a self-contained executable with PyInstaller.

### Build steps

1. Install Tesseract on Windows, or place a portable Tesseract folder at build_assets/tesseract.
2. Install the Python dependencies in your virtual environment.
3. Run:

   build_exe.bat

### Output

PyInstaller creates the executable in the dist folder as dl_scanner.exe.

### Notes

- The build script bundles Tesseract into the executable so the app does not depend on a local Tesseract install at runtime.
- If you want to use a portable copy, the folder must contain tesseract.exe and the tessdata directory.

## Android App

The Android version is a separate Kivy app in android_app.

It provides:

- A live camera preview
- A capture button
- Offline OCR using Google ML Kit on Android
- ID parsing
- Excel export into the app's writable storage

### Android Requirements

- Linux, WSL2, or another Linux-compatible environment for Buildozer
- Python 3
- Java JDK
- Android SDK and NDK as required by Buildozer
- Buildozer installed in the Android build environment

### Install Android dependencies

From inside android_app:

    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    pip install buildozer

### Build the APK

From inside android_app:

    buildozer -v android debug

### Output

The generated APK is written to the bin folder.

### Notes

- The Android app does not use cloud credentials.
- OCR runs offline on Android through ML Kit.
- The captured image and Excel export are stored in the app's user data directory on the device.

## Dependencies

Desktop dependencies are listed in the root requirements.txt.

Android dependencies are listed in android_app/requirements.txt.

## Troubleshooting

- If the desktop app cannot find Tesseract, install it or place a portable copy in build_assets/tesseract before building the .exe.
- If the camera does not open, make sure no other app is using it and confirm the correct camera index in config.py.
- If the Android build fails, use a Linux or WSL2 environment and confirm Buildozer, Java, and the Android SDK/NDK are installed.

## License

Add your preferred license here if you plan to distribute the project.
