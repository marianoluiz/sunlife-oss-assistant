# Standard Operating Procedure: Post-Imaging Configuration

Follow these steps once the OS has been successfully imaged and the laptop is booted.

## 1. User Certificate Setup
1. Open the start menu and search for **Manage User Certificates** (certmgr.msc).
2. Expand the **Personal** folder.
3. Right-click, navigate to **All Tasks**, and select **Request Certificate...**.
4. Follow the prompts to complete the certificate request.

## 2. Browser Configuration
1. Open Google Chrome.
2. Navigate to Google Extensions.
3. Install and enable the **MS Single Sign On** (Microsoft Single Sign On) extension.

## 3. Software Installation
1. Download and install **Microsoft Teams** (DL Teams).

## 4. System Synchronization
1. Open **Command Prompt (cmd)**.
2. Run the following command to force a Group Policy update and sync configurations:
   ```cmd
   gpupdate /force
   ```
