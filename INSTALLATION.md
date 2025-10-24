# Installation Guide

This guide will walk you through installing the GPT AI Chat Sidebar add-on for Anki 25.x.

## Prerequisites

Before you begin, ensure you have:

1. **Anki 25.x or later** installed
   - Download from: https://apps.ankiweb.net/
   - This add-on is designed for Anki 25.x with Qt 6 and Python 3.11

2. **OpenAI API Key**
   - Sign up at: https://platform.openai.com/
   - Navigate to: https://platform.openai.com/api-keys
   - Create a new API key and save it securely

3. **Python 3.11+** (usually bundled with Anki)

## Step 1: Install the Add-on

### Method 1: From Source (Recommended for Development)

1. Download or clone this repository:
   ```bash
   git clone https://github.com/bparso10/ankinfinity.git
   ```

2. Locate your Anki add-ons directory:
   - **Windows**: `%APPDATA%\Anki2\addons25\`
   - **macOS**: `~/Library/Application Support/Anki2/addons25/`
   - **Linux**: `~/.local/share/Anki2/addons25/`

3. Copy the `ankinfinity` folder to your add-ons directory, or create a symbolic link:

   **Windows (Command Prompt as Administrator):**
   ```cmd
   mklink /D "%APPDATA%\Anki2\addons25\ankinfinity" "C:\path\to\ankinfinity"
   ```

   **macOS/Linux:**
   ```bash
   ln -s /path/to/ankinfinity ~/Library/Application\ Support/Anki2/addons25/ankinfinity
   # or for Linux:
   ln -s /path/to/ankinfinity ~/.local/share/Anki2/addons25/ankinfinity
   ```

### Method 2: Manual Installation

1. Download the latest release
2. Extract the zip file
3. Copy all files to a new folder in your Anki add-ons directory
4. Name the folder something memorable (e.g., `gpt_chat_sidebar`)

## Step 2: Install Python Dependencies

The add-on requires the `openai` Python package. Install it using one of these methods:

### Method 1: Using Anki's Bundled Python (Recommended)

**Windows:**
```cmd
cd "C:\Program Files\Anki"
python -m pip install openai
```

**macOS:**
```bash
/Applications/Anki.app/Contents/MacOS/python -m pip install openai
```

**Linux:**
```bash
# Find Anki's Python
which anki
# Usually at /usr/bin/anki or /usr/local/bin/anki

# Install using system Python (if Anki uses it)
pip3 install openai
```

### Method 2: Using System Python

If Anki uses your system Python:
```bash
pip install openai
```

### Method 3: Within Anki (Alternative)

1. Open Anki
2. Go to **Tools > Add-ons**
3. Select the add-on
4. Click **View Files**
5. Create a file named `install_deps.py` with:
   ```python
   import subprocess
   import sys

   subprocess.check_call([sys.executable, "-m", "pip", "install", "openai"])
   ```
6. Run it from Anki's debug console (**Tools > Add-ons > [Select addon] > View Files**, then run the script)

## Step 3: Configure the Add-on

1. **Restart Anki** after installing the add-on and dependencies

2. When you first open Anki, the add-on will prompt you for your OpenAI API key
   - Paste your API key from Step 0
   - Click OK

3. Alternatively, configure manually:
   - Go to **Tools > Add-ons**
   - Select **GPT AI Chat Sidebar**
   - Click **Config**
   - Add your API key to the `openai_api_key` field:
     ```json
     {
       "openai_api_key": "sk-your-api-key-here",
       ...
     }
     ```
   - Click **OK**
   - Restart Anki

## Step 4: Verify Installation

1. Open Anki
2. Go to **Tools > AI Chat**
3. The chat sidebar should appear on the right side of the window
4. Review a card (any deck)
5. Type a test question: "Hello, can you help me?"
6. Click **Send**

If you receive a response, the installation was successful!

## Troubleshooting

### "Module 'openai' not found"

The `openai` package is not installed in the correct Python environment.

**Solution:**
1. Find Anki's Python executable
2. Run: `[anki-python] -m pip install openai`
3. Restart Anki

### "Authentication failed" or "Invalid API key"

Your API key is incorrect or not properly configured.

**Solution:**
1. Verify your API key at https://platform.openai.com/api-keys
2. Ensure there are no extra spaces or characters
3. Update the configuration:
   - **Tools > Add-ons > GPT AI Chat Sidebar > Config**
   - Replace the `openai_api_key` value
   - Restart Anki

### Sidebar doesn't appear

**Solution:**
1. Check that the add-on is enabled:
   - **Tools > Add-ons**
   - Ensure checkbox next to **GPT AI Chat Sidebar** is checked
2. Try the menu option:
   - **Tools > AI Chat**
3. Restart Anki

### "Rate limit exceeded"

You're making too many requests to the OpenAI API.

**Solution:**
- Wait a few minutes before trying again
- Check your OpenAI usage limits
- Consider upgrading your OpenAI plan if needed

### Cards not appearing in context

The add-on captures cards during review. Ensure:
- You're in the **Review** screen (not Browse or Deck list)
- A card is currently displayed
- "Include card context" checkbox is enabled in the sidebar

## Updating the Add-on

1. Download the latest version
2. Replace all files in your add-on directory
3. Restart Anki
4. Your configuration will be preserved

## Uninstalling

1. Go to **Tools > Add-ons**
2. Select **GPT AI Chat Sidebar**
3. Click **Delete**
4. Restart Anki

Your OpenAI API key will be removed from Anki's configuration when you delete the add-on.

## Getting Help

If you encounter issues not covered here:

1. Check the [README.md](README.md) for usage information
2. Review the [GitHub Issues](https://github.com/bparso10/ankinfinity/issues)
3. Create a new issue with:
   - Anki version
   - Operating system
   - Error messages (from **Tools > Add-ons > [Select addon] > View Files > errors.log**)
   - Steps to reproduce

## Next Steps

Once installed, check out:
- [README.md](README.md) - Full documentation
- [config.md](config.md) - Configuration options
- Example use cases and tips

Happy learning with AI assistance!
