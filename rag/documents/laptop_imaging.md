# Standard Operating Procedure: Laptop Imaging

This document outlines the step-by-step procedures for imaging a new laptop.

## 1. BIOS Configuration & Preparation
1. **Restart** the laptop.
2. Press **F1** during startup to enter the **BIOS**.
3. Navigate to the **BIOS settings** to locate and record the **MAC ADDRESS**.

## 2. Deployment Cart Setup
1. Access the deployment system (referenced as **ABC**).
2. Navigate to **DEPLOYMENT CART** > **NEW COMPUTER** > **IMAGE COMPUTER SCRATCH**.
3. Fill out the Deployment Cart details as required (referencing the system capture):
   * **Country:** (e.g., Philippines)
   * **Hardware:** (e.g., ThinkPad T14 Gen...)
   * **Usage:** (e.g., Staffed)
   * **Target Computer Name:** [Enter or Get new name]
   * **Target OS:** (e.g., Windows 11 23H2 (Mainstream))
   * **Target Wired MAC:** [Enter the MAC address retrieved from BIOS]
   * **User Name:** [Enter user]
   * **Language:** (e.g., English (United States))
   * **Time Zone:** [Select appropriate time zone]
   * **Role:** (e.g., Core Enterprise Apps)
   * **Domain:** [Select appropriate domain]
4. Once all details are filled, click **Build**.

## 3. Booting to Image
1. In the laptop's BIOS, navigate to **Security** > **Secure Boot** (configure as required by standard policy).
2. Press **F10** to save the BIOS settings and exit.
3. Upon restart, press **F12** to open the boot menu.
4. Select the **USB** drive to boot from the imaging media.
