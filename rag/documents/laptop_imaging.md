# Standard Operating Procedure: Laptop Imaging

| Field | Value |
| --- | --- |
| Document ID | SL-SOP-IT-001 |
| Version | 2.3 |
| Owner | End User Computing, Global Technology Operations |
| Last reviewed | 2026-07-15 |
| Applies to | All newly provisioned Windows laptops (Lenovo ThinkPad T14/T16 Gen 4, Dell Latitude 7450) |

## 1. Purpose

This procedure defines the standard process for preparing and imaging a new laptop before it is issued to an employee. Following this process ensures consistent hardware configuration, correct Active Directory enrollment, and a clean baseline OS image free of driver conflicts or stale software.

## 2. Scope

Applies to all standard laptop models ordered through the Global Procurement catalog. Non-standard equipment (development workstations with elevated hardware, lab machines) must be imaged under the direction of the requesting team's IT coordinator.

## 3. Prerequisites

1. The laptop must have a confirmed procurement record with a valid asset tag and purchase order number.
2. Confirm the employee's country, role, and language requirements before starting — these values are captured in the deployment system.
3. Verify the imaging USB media is version 11.0.4 or newer and signed by Global Technology Operations.
4. Ensure the deployment station (referenced as **ABC**) is online and the user running the image has the **Image Operator** role.

## 4. BIOS Configuration & Preparation

1. Power on the laptop and press **F1** during startup to enter the BIOS setup utility.
2. Navigate to the system information screen and **record the Wired MAC address** — this is required for the deployment entry.
3. Confirm the BIOS date and time are correct; an incorrect clock will break certificate validation during the image process.
4. Set the BIOS language to **English (United States)** unless the target employee requires another locale.
5. Leave **Secure Boot** enabled per the default security baseline. Disable it only if the imaging media requires legacy boot, and re-enable it immediately after imaging.

## 5. Deployment Cart Setup

1. Access the deployment system (**ABC**) and log in with your Image Operator account.
2. Navigate to **Deployment Cart** > **New Computer** > **Image Computer Scratch**.
3. Complete the deployment cart details:
   - **Country:** Philippines (or the employee's country of record)
   - **Hardware:** ThinkPad T14 Gen 4 (select the exact model from the list)
   - **Usage:** Staffed (or Kiosk / Lab as applicable)
   - **Target Computer Name:** use the asset tag-derived name or click **Get new name** to auto-generate
   - **Target OS:** Windows 11 23H2 (Mainstream)
   - **Target Wired MAC:** the MAC address recorded in Section 4
   - **User Name:** the employee's Windows user ID
   - **Language:** English (United States)
   - **Time Zone:** Asia/Manila unless the employee is assigned to another region
   - **Role:** Core Enterprise Apps (default), or the role requested at procurement
   - **Domain:** SUNLIFE.PH for Philippines-based employees; otherwise the region's domain
4. Review all fields, then click **Build**. Do not proceed until the build request returns a success status.
5. If the build fails, note the error code and resolve per the troubleshooting matrix in Section 9.

## 6. Booting to Image

1. In the BIOS, open **Security** > **Secure Boot** and confirm it is set to the standard policy profile.
2. Press **F10** to save the BIOS settings and exit.
3. During the restart, press **F12** to open the boot menu.
4. Select the **USB drive** to boot from the imaging media.
5. The imaging process will run unattended. Do not remove the USB drive until the deployment system reports **Complete**.

## 7. Post-Imaging Verification

After the image completes and the laptop restarts into Windows:

1. Verify the device appears in **ABC** with status **Provisioned**.
2. Confirm the computer name matches the deployment entry.
3. Confirm the laptop is joined to the correct domain: open **Command Prompt** and run `systeminfo | findstr /B /C:"Domain"`.
4. Confirm Windows is activated: **Settings** > **System** > **Activation** should show "Active".
5. Confirm BitLocker is on: **Settings** > **Privacy & Security** > **Device encryption**.
6. Confirm the correct model drivers are installed in **Device Manager** (no unknown devices, no yellow flags).

## 8. Handoff

1. Apply the standard asset label and record the serial number, asset tag, and computer name in the asset management system.
2. Hand the laptop to the employee together with the imaging checklist and the onboarding document (SL-SOP-HR-010).
3. Advise the employee that first login completes personalization and certificate provisioning.

## 9. Troubleshooting

| Symptom | Likely cause | Action |
| --- | --- | --- |
| Build request fails with code 4x | Duplicate computer name | Generate a new name and retry |
| USB not recognized at boot | Media not signed / wrong version | Rebuild media from version 11.0.4+ |
| Image stuck at "Configuring settings" | Incorrect time zone or language | Cancel, correct deployment entry, re-run |
| Device not domain-joined after image | MAC mismatch in deployment entry | Verify MAC against BIOS, correct, re-image |

## 10. Escalation

If an issue cannot be resolved from Section 9, open a ticket with Global Technology Operations (queue **EUC-IMAGING**) and include the deployment error code, the laptop serial number, and a screenshot of the ABC status screen.
