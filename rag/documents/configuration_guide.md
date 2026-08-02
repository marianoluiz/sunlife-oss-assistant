# Standard Operating Procedure: Post-Imaging Configuration

| Field | Value |
| --- | --- |
| Document ID | SL-SOP-IT-002 |
| Version | 2.1 |
| Owner | End User Computing, Global Technology Operations |
| Last reviewed | 2026-07-15 |
| Applies to | All employees with a newly imaged Windows laptop |

## 1. Purpose

This procedure covers the required configuration steps performed on a laptop after imaging and before the employee is considered fully operational. It ensures certificates, browser single sign-on, collaboration tools, and policy synchronization are correctly provisioned.

## 2. Scope

Applies to the standard employee build. Specialized roles (finance, legal, developers) may receive additional software through the role packages referenced in Section 6.

## 3. Prerequisites

1. The laptop must have completed imaging per SL-SOP-IT-001 and be joined to the domain.
2. The employee must have an active Sun Life user account and have completed first login to trigger profile creation.
3. The employee must be connected to the corporate network or VPN for the steps below.

## 4. User Certificate Setup

1. Open the **Start** menu and search for **Manage User Certificates** (`certmgr.msc`).
2. Expand the **Personal** folder.
3. Right-click, navigate to **All Tasks**, and select **Request Certificate...**.
4. Select the **Sun Life Enterprise User** certificate template and complete the request.
5. Verify the certificate appears under **Personal** > **Certificates** with a valid date range.
6. If the request fails, confirm the employee is on the corporate network and that the issuing CA is reachable; retry after `gpupdate /force`.

## 5. Browser Configuration

1. Open **Google Chrome**.
2. Navigate to **Chrome Web Store** > **Extensions**.
3. Install and enable the **MS Single Sign On** extension (Microsoft Single Sign On).
4. Sign in once with the corporate account and confirm the extension prompts for single sign-on on Microsoft sites.
5. Set the corporate sign-in profile as the default profile so the extension persists.

## 6. Software Installation

1. From the Software Center, install **Microsoft Teams** (DL Teams).
2. Install the **Sun Life Essentials** package, which includes:
   - Company Bookmark bar and start page
   - PDF viewer and document pack
   - VPN client launcher (see SL-SOP-IT-005 for VPN setup)
3. Install any role-specific packages listed for the employee's job family (e.g., **Finance Pack**, **Legal Pack**, **Developer Tools Pack**).

## 7. System Synchronization

1. Open **Command Prompt** as the standard user (elevation is not required for this step).
2. Run the following command to force a Group Policy update and synchronize configuration:
   ```cmd
   gpupdate /force
   ```
3. Wait for the message **Computer Policy update has completed successfully** and the equivalent user policy message.
4. Restart the laptop once so scheduled tasks and printers provision correctly.

## 8. Verification Checklist

1. User certificate present and valid (Section 4).
2. MS Single Sign On extension enabled and signed in (Section 5).
3. Microsoft Teams installed, launched once, and signed in (Section 6).
4. `gpupdate /force` completed without errors (Section 7).
5. Default printer assigned and visible under **Settings** > **Devices** > **Printers & scanners**.
6. OneDrive for Business is configured to back up the Desktop, Documents, and Pictures folders.

## 9. Escalation

Configuration steps that fail after two retry attempts should be escalated to Global Technology Operations (queue **EUC-CONFIG**) with the laptop asset tag, the employee ID, and the exact error message shown.
