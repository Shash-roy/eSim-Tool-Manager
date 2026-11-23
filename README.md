# eSim Automated Tool Manager

A cross-platform Python CLI utility designed to automate the installation, version verification, and action logging of external EDA tools (such as **KiCad** and **Ngspice**) required by **eSim**.

---
## Demo video

[Watch demo video on youtube](https://youtu.be/0GylujaahHQ)

## Key Features

* **Automated Tool Installation & Version Control (Requirement 1):**
  * Automatically detects the host Operating System (**Linux** or **Windows**).
  * Maps each supported tool to its eSim-verified target version using a decoupled `tools_registry.json` configuration file.
  * Invokes native package managers (`apt` on Debian/Ubuntu Linux, `winget` on Windows) to download and install the required tool versions automatically.
* **Interactive CLI & Action Logging (Requirement 5):**
  * Menu-driven command-line interface requiring no flag memorization.
  * Displays an inventory table comparing required tool versions against locally installed versions.
  * Records all session activities, installations, and errors in `esim_manager.log`, viewable directly from the CLI.

---

## Project Structure

```text
eSim_Tool_Manager/
├── esim_tool_manager.py     # Main Python CLI implementation
├── tools_registry.json      # Tool metadata, target versions, and OS install commands
├── Design_Document.md       # System architecture and module breakdown
└── README.md                # Setup and execution instructions
```

---

## Prerequisites

* **Python:** Python 3.6 or higher (uses Python standard libraries only — no external `pip` packages needed).
* **Operating System:**
  * **Linux:** Debian/Ubuntu-based distribution with `apt` package manager.
  * **Windows:** Windows 10/11 with `winget` (App Installer) enabled.
* **Privileges:** `sudo` access on Linux or Administrator privileges on Windows when running tool installations.

---

## Installation & Setup

1. **Clone this repository:**
   ```bash
   git clone <your-private-repository-url>
   cd eSim_Tool_Manager
   ```

2. **Verify project files:**
   Ensure `esim_tool_manager.py` and `tools_registry.json` are in the same directory.

---

## How to Run & Test

Launch the interactive CLI from your terminal:

```bash
python esim_tool_manager.py
```
*(On Linux systems where `python` points to Python 2, run `python3 esim_tool_manager.py` instead).*

### Testing Each Feature

Once the main menu appears, test the functionality using options `1` through `4`:

1. **View Tools & Version Status (Option `1`):**
   * Checks your OS (`Linux` or `Windows`), queries local tool binaries, and prints a formatted table showing the required version alongside the currently installed version/status.
2. **Install a Tool (Option `2`):**
   * Prompts for a tool name (`kicad` or `ngspice`).
   * Automatically executes the corresponding OS-specific installation command from `tools_registry.json` for the target version.
3. **View Action Logs (Option `3`):**
   * Reads `esim_manager.log` and displays timestamped records of all version checks, installation attempts, and errors.
4. **Exit (Option `4`):**
   * Cleanly exits the CLI and logs the session termination.

---

## Extending Tool Support

To add a new external tool to the manager without modifying Python code, add a new entry under `"tools"` in `tools_registry.json`:

```json
"tool_name": {
    "description": "Short tool description",
    "required_version": "1.0.0",
    "version_cmd": "tool_name --version",
    "install_cmds": {
        "Windows": "winget install -e --id Publisher.ToolName",
        "Linux": "sudo apt-get update && sudo apt-get install -y tool_name"
    }
}
```
