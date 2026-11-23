#!/usr/bin/env python3
"""
eSim Automated Tool Manager (Prototype)
Focuses on:
- Requirement 1: Automated Tool Installation & Version Control (Linux/Windows)
- Requirement 5: Interactive CLI User Interface & Action Logging
"""

import os
import sys
import json
import logging
import platform
import subprocess

REGISTRY_FILE = "tools_registry.json"
LOG_FILE = "esim_manager.log"

# Configure logging to file (for action history)
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

class ToolManager:
    def __init__(self, registry_path):
        self.os_type = platform.system()
        self.registry = self._load_registry(registry_path)

    def _load_registry(self, path):
        try:
            with open(path, 'r') as f:
                return json.load(f).get("tools", {})
        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(f"[ERROR] Failed to load registry file '{path}': {e}")
            logging.error(f"Failed to load registry: {e}")
            sys.exit(1)

    def _run_command(self, cmd, capture=True):
        """Executes a system shell command safely."""
        try:
            result = subprocess.run(
                cmd,
                shell=True,
                check=True,
                stdout=subprocess.PIPE if capture else None,
                stderr=subprocess.PIPE if capture else None,
                text=True
            )
            return True, result.stdout.strip() if capture else ""
        except subprocess.CalledProcessError as e:
            err_msg = e.stderr.strip() if capture and e.stderr else str(e)
            return False, err_msg

    def _get_installed_version(self, tool_data):
        """Checks if a tool is present and parses its version line."""
        version_cmd = tool_data.get("version_cmd")
        if not version_cmd:
            return "Unknown"
        
        success, output = self._run_command(version_cmd, capture=True)
        if success and output:
            # Return the first line of the version output cleanly
            return output.splitlines()[0][:30]
        return "Not Installed"

    def view_tools(self):
        """Displays supported tools, required versions, and local installed versions."""
        print(f"\n--- eSim Tool Inventory (Detected OS: {self.os_type}) ---")
        print(f"{'Tool':<12} | {'Required Ver.':<15} | {'Installed Status/Ver.'}")
        print("-" * 60)

        for tool_name, data in self.registry.items():
            req_ver = data.get("required_version", "N/A")
            inst_ver = self._get_installed_version(data)
            print(f"{tool_name.capitalize():<12} | {req_ver:<15} | {inst_ver}")
        print("-" * 60)
        logging.info("User viewed tool inventory and versions.")

    def install_tool(self, tool_name):
        """Downloads and installs the required version of a tool for the current OS."""
        tool_key = tool_name.lower().strip()
        if tool_key not in self.registry:
            msg = f"Tool '{tool_name}' is not recognized in the registry."
            print(f"[ERROR] {msg}")
            logging.warning(msg)
            return

        if self.os_type not in ["Linux", "Windows"]:
            msg = f"Unsupported OS '{self.os_type}'. Only Linux and Windows are supported."
            print(f"[ERROR] {msg}")
            logging.error(msg)
            return

        tool_data = self.registry[tool_key]
        req_ver = tool_data.get("required_version")
        install_cmd = tool_data.get("install_cmds", {}).get(self.os_type)

        print(f"\n[INFO] Preparing to install {tool_key.capitalize()} (Target Version: {req_ver}) on {self.os_type}...")
        logging.info(f"Started installation of {tool_key} (v{req_ver}) on {self.os_type}.")

        success, err = self._run_command(install_cmd, capture=False)

        if success:
            msg = f"Successfully installed {tool_key.capitalize()} (v{req_ver})."
            print(f"\n[SUCCESS] {msg}")
            logging.info(msg)
        else:
            msg = f"Installation failed for {tool_key.capitalize()}. Check privileges or network."
            print(f"\n[ERROR] {msg}")
            logging.error(f"{msg} Details: {err}")

    def view_logs(self):
        """Reads and displays the action log history to the user."""
        print("\n--- Action Log History ---")
        if not os.path.exists(LOG_FILE):
            print("No logs recorded yet.")
            return

        with open(LOG_FILE, 'r') as f:
            logs = f.read().strip()
            print(logs if logs else "Log file is empty.")
        print("--------------------------")


def interactive_cli():
    manager = ToolManager(REGISTRY_FILE)
    logging.info("eSim Tool Manager CLI started.")

    while True:
        print("\n==========================================")
        print("      eSim Automated Tool Manager")
        print("==========================================")
        print("1. View Tools & Version Status")
        print("2. Install a Tool (Auto OS & Version)")
        print("3. View Action Logs")
        print("4. Exit")
        
        choice = input("\nSelect an option (1-4): ").strip()

        if choice == "1":
            manager.view_tools()
        elif choice == "2":
            available = ", ".join(manager.registry.keys())
            tool = input(f"Enter tool name to install ({available}): ")
            manager.install_tool(tool)
        elif choice == "3":
            manager.view_logs()
        elif choice == "4":
            print("Exiting eSim Tool Manager. Goodbye!")
            logging.info("eSim Tool Manager CLI exited.")
            break
        else:
            print("[!] Invalid choice. Please enter a number between 1 and 4.")


if __name__ == "__main__":
    interactive_cli()