# DSi2CIA Downloader

Read all the description, especially the end.

### 🔄 UPDATE 26/08/2026:

- Added Flipnote Studio between the cias
- Now you can choose between American or European region cias

This is a program that lets you install DSi System app CIAs to use them on a 3DS, including the DSi System Settings. 

**IMPORTANT:** The two cias of DSi System Settings perfectly works with european 3ds. If you have region-changed your console or you have an american 3ds, it may not work, even though it should be region-free. You can always delete the cias you've installed and the TWL files you've put into the shared1 folder if they won't work.

### 🌍 Supported Languages
The tool executable (.exe) is available in multiple languages:
* English
* English (US)
* French
* Spanish
* Italian
* Netherlands
* German
* Portuguese (including Brazilian Portuguese)
* Russian
* Japanese

### 📦 Package Contents
* Main program (.exe and .py versions)
* A folder containing the necessary DSi System Settings files (region free)

---

## 🛠️ Installation & Requirements

> [!IMPORTANT]
> **Windows x64 Users (Windows 10/11):** You can directly run the GUI `.exe` file included in the zip.
> **Other Operating Systems:** If you are running 32-bit Windows, macOS, or Linux, ensure you have Python installed and follow the specific instructions below to run the `.py` version.

---

### Windows (32-bit / x32)

1. Download and install Python from the official website. 
   *(Make sure to check the box **"Add python.exe to PATH"** during installation).*
2. Open the **Command Prompt** (search for `cmd` in the Windows start menu).
3. Install the required library by running:
   ```bash
   pip install customtkinter
   ```
4. To run the app, double-click the `main.py` file or type this in the Command Prompt:
   ```bash
   python "main.py"
   ```

---

### 🍎 macOS (Mac)

1. Open the **Terminal** (press `Cmd + Space`, type `Terminal`, and press `Enter`).
2. Install the required library by running:
   ```bash
   pip3 install customtkinter
   ```
   *(Note: If your system says `pip3` or `python3` is missing, download and run the installer from the official Python website first).*
3. To run the app, type this in the Terminal:
   ```bash
   python3 "main.py"
   ```

---

### 🐧 Linux (Ubuntu, Debian, Mint, etc.)

Linux systems usually have Python pre-installed, but they often lack the package manager (`pip`) and graphical user interface support (`tkinter`) by default.

1. Open the **Terminal** (shortcut: `Ctrl + Alt + T`).
2. Install the required system components by running:
   ```bash
   sudo apt update && sudo apt install python3-pip python3-tk -y
   ```
3. Install the required library by running:
   ```bash
   pip3 install customtkinter
   ```
4. To run the app, type this in the Terminal:
   ```bash
   python3 "main.py"
   ```

## 🕊️ A Personal Note

Even though I surely did a good job with this, I want to say to others that life isn't just this. Being creative is fine, but it doesn't have to become an addiction. The only one who can give us real peace and joy is God, and He loved so much the world that He gave His only Son Jesus. Real life is more than these consoles. That's why I rarely use all of this, because I know there's a world to discover and to live as a gift of God. This message is an expression of faith, not to convince others. 

### 📖 John 3:16-17
> ¹⁶ *For God so loved the world that he gave his one and only Son, that whoever believes in him shall not perish but have eternal life.*  
> ¹⁷ *For God did not send his Son into the world to condemn the world, but to save the world through him.*

---

Hope you enjoy the project!
