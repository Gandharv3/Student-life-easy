name: Build APK

on:
  push:
    branches: [ main ]
  workflow_dispatch:

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout code
        uses: actions/checkout@v4

      - name: Setup Java 17
        uses: actions/setup-java@v4
        with:
          distribution: 'temurin'
          java-version: '17'

      - name: Setup Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.10'

      - name: Install dependencies
        run: |
          sudo apt-get update
          sudo apt-get install -y git zip unzip autoconf libtool pkg-config zlib1g-dev libncurses5-dev libncursesw5-dev cmake libffi-dev libssl-dev
          pip install --upgrade pip wheel setuptools virtualenv
          pip install buildozer cython

      - name: Auto-fix buildozer.spec
        run: |
          python3 -c '
          import os, re

          path = "buildozer.spec"
          if not os.path.exists(path):
              raise FileNotFoundError("buildozer.spec not found in repo root")

          with open(path, "r", encoding="utf-8", errors="ignore") as f:
              text = f.read()

          # Fix broken first header if needed
          text = re.sub(r"^\s*app\]\s*$", "[app]", text, count=1, flags=re.M)
          if "[app]" not in text:
              text = "[app]\n\n" + text

          # Ensure main.py exists if missing
          if not os.path.exists("main.py"):
              with open("main.py", "w", encoding="utf-8") as mf:
                  mf.write("from kivy.app import App\nfrom kivy.uix.label import Label\n\nclass MainApp(App):\n    def build(self):\n        return Label(text=\"Student Life Easy\")\n\nMainApp().run()\n")

          defaults = {
              "title": "Student Life Easy",
              "package.name": "studentlifeeasy",
              "package.domain": "org.example",
              "source.dir": ".",
              "source.include_exts": "py,png,jpg,kv,atlas",
              "version": "0.1",
              "requirements": "python3,kivy",
              "orientation": "portrait",
              "fullscreen": "0",
              "android.api": "33",
              "android.minapi": "21",
              "android.build_tools_version": "33.0.2",
              "android.accept_sdk_license": "True",
          }

          for key, val in defaults.items():
              pattern = rf"^[#\s]*{re.escape(key)}\s*=.*$"
              line = f"{key} = {val}"
              if re.search(pattern, text, flags=re.M):
                  text = re.sub(pattern, line, text, flags=re.M)
              else:
                  text = re.sub(r"(\[app\]\s*\n)", rf"\1{line}\n", text, count=1)

          with open(path, "w", encoding="utf-8") as f:
              f.write(text)
          print("Auto-fix completed successfully.")
          '

      - name: Build APK
        run: buildozer android debug

      - name: Upload APK
        uses: actions/upload-artifact@v4
        with:
          name: android-apk
          path: bin/*.apk
