# Design Document: eSim Automated Tool Manager

## 1. Overview
The **eSim Automated Tool Manager** is a cross-platform Python Command-Line Interface (CLI) utility built to streamline the installation, version verification, and activity logging of external Electronic Design Automation (EDA) tools required by **eSim** (such as **KiCad** and **Ngspice**). Instead of requiring users to manually locate compatible builds and run platform-specific commands across different operating systems, the manager automates version-controlled setup and maintains a persistent audit log.

---

## 2. Scope & Requirements Addressed

This prototype specifically implements **Requirement 1** and **Requirement 5**:

1. **Tool Installation Management (Requirement 1):**
   * **OS Compatibility:** Automatically detects the host operating system (`Linux` or `Windows`) at runtime.
   * **Version Control:** Maps each external tool to its eSim-verified target version using a centralized JSON configuration (`tools_registry.json`).
   * **Automated Setup:** Delegates installation to native OS package managers (`apt` on Debian/Ubuntu Linux, `winget` on Windows) to minimize manual steps.

2. **User Interface & Logging (Requirement 5):**
   * **Interactive CLI:** Provides a simple, menu-driven interface so users do not need to memorize command-line flags.
   * **Inventory & Version View:** Displays a formatted comparison table of required tool versions against locally installed versions.
   * **Action Logging:** Records all session events, version checks, installations, and error diagnostics in `esim_manager.log`, viewable directly within the CLI.

---

## 3. System Architecture

The application follows a decoupled, data-driven design separating execution logic (`esim_tool_manager.py`) from tool metadata (`tools_registry.json`):

```text
+-------------------------------------------------------+
|              Interactive CLI (interactive_cli)         |
|  [1] View Tools   [2] Install Tool   [3] View Logs    |
+---------------------------+---------------------------+
                            |
                            v
+-------------------------------------------------------+
|              Core Controller (ToolManager)            |
|  - OS Detection (platform.system)                     |
|  - Version Inspector (_get_installed_version)         |
|  - Installer Engine (install_tool)                    |
|  - Log Reader (view_logs)                             |
+--------+------------------+------------------+--------+
         |                  |                  |
         v                  v                  v
+----------------+ +-----------------+ +----------------+
| Tool Registry  | | System Shell    | | Logging Engine |
| (tools_        | | (subprocess)    | | (esim_manager  |
|  registry.json)| | apt / winget    | |  .log)         |
+----------------+ +-----------------+ +----------------+
```

---

## 4. Module Breakdown

| Component / Method | Responsibility |
| :--- | :--- |
| **`interactive_cli()`** | Entry point that renders the menu loop, validates user input (`1`–`4`), and routes actions to `ToolManager`. |
| **`ToolManager.__init__()`** | Initializes the controller, detects the host OS via `platform.system()`, and loads the tool registry. |
| **`_load_registry()`** | Parses `tools_registry.json` and handles missing or malformed JSON files gracefully. |
| **`_run_command()`** | Wrapper around `subprocess.run()` that safely executes shell commands and captures `stdout`/`stderr`. |
| **`_get_installed_version()`** | Executes each tool's `version_cmd` (e.g., `kicad-cli version`) to check local presence and extract the installed version string. |
| **`view_tools()`** | Formats and prints an inventory table displaying each tool's required version alongside its local installation status. |
| **`install_tool()`** | Validates tool support and OS compatibility, retrieves the OS-specific package manager command, runs the installation, and logs the result. |
| **`view_logs()`** | Reads `esim_manager.log` and prints the timestamped history of actions to the terminal. |

---

## 5. Data Registry Schema (`tools_registry.json`)

Tool definitions are stored externally in JSON format so new EDA tools can be added without modifying Python code:

```json
{
    "tools": {
        "kicad": {
            "description": "Cross-platform Electronics Design Automation Suite",
            "required_version": "7.0.0",
            "version_cmd": "kicad-cli version",
            "install_cmds": {
                "Windows": "winget install -e --id KiCad.KiCad --version 7.0.0",
                "Linux": "sudo add-apt-repository --yes ppa:kicad/kicad-7.0 && sudo apt update && sudo apt install -y kicad"
            }
        }
    }
}
```

---

## 6. Execution Workflow

1. **Initialization:** On startup, `ToolManager` detects the host OS (`Linux` or `Windows`) and loads `tools_registry.json`.
2. **Version Inspection (Option 1):** `view_tools()` iterates through the registry, executes each tool's `version_cmd`, and outputs a comparison table of required vs. installed versions.
3. **Automated Installation (Option 2):** `install_tool()` looks up the requested tool, selects the command matching `self.os_type`, executes it via `_run_command()`, and displays success or error feedback.
4. **Audit & Troubleshooting (Option 3):** Every major action (`INFO`, `WARNING`, `ERROR`) is appended with a timestamp to `esim_manager.log`, which `view_logs()` renders on demand.

---

## 7. Key Design Choices

* **Zero Third-Party Python Dependencies:** Built exclusively using Python standard libraries (`os`, `sys`, `json`, `logging`, `platform`, `subprocess`) so the manager runs immediately on any fresh Python 3.6+ environment without requiring `pip` setup first.
* **Native Package Manager Integration:** Uses `apt` on Linux and `winget` on Windows to ensure reliable binary verification, clean dependency resolution, and OS-level stability.
* **Extensibility:** Adding support for additional tools (such as GHDL or Verilator) only requires adding a new JSON object to `tools_registry.json`.
