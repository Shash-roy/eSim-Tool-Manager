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
| (tools_
