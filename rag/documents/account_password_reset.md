# Standard Operating Procedure: Account & Password Management

| Field | Value |
| --- | --- |
| Document ID | SL-SOP-IT-003 |
| Version | 2.0 |
| Owner | Global Identity & Access Management |
| Last reviewed | 2026-07-15 |
| Applies to | All employees, contractors, and temporary staff |

## 1. Purpose

This procedure covers the Sun Life account lifecycle: password policy, self-service reset, account lockout handling, and MFA recovery. Following these steps resolves most access issues without opening a ticket.

## 2. Password Policy

Passwords must meet the following requirements:

1. Minimum length of 14 characters.
2. Must contain characters from at least three of the four classes: uppercase, lowercase, digits, and symbols.
3. Must not contain the user's name, employee ID, or common words found on the block list.
4. Passwords are valid for 90 days; a grace reminder appears 14 days before expiry.
5. Password history prevents reuse of the last 5 passwords.

## 3. Self-Service Password Reset

1. On the login screen, select **I forgot my password**.
2. Use the self-service portal and verify identity with your registered MFA method or recovery email.
3. Set the new password following the policy in Section 2.
4. If self-service is unavailable, contact the Service Desk and verify your identity with two factors before a reset is performed.

## 4. Account Lockout

1. Five consecutive failed login attempts lock the account for 30 minutes.
2. Do not keep retrying; each attempt extends the window.
3. If the account remains locked after 30 minutes, use self-service reset or contact the Service Desk.
4. Lockouts that recur repeatedly may indicate a security issue — report per SL-SOP-SEC-020.

## 5. Multi-Factor Authentication (MFA)

1. All employees must enroll in MFA within 24 hours of account activation.
2. Supported methods: corporate authenticator app, hardware token, or verified phone number.
3. To change the registered device, verify identity via an already-registered method, then register the new device in the MFA portal.
4. If all methods are lost, visit the Service Desk in person with a valid ID to be re-enrolled.

## 6. Account Recovery for Departing Employees

1. On separation, HR initiates account deactivation per the offboarding checklist.
2. Access is suspended at end of day on the separation date.
3. Mailbox and file access is handed to the manager or successor per HR instructions.
4. Deactivated accounts are retained for 90 days before deletion, in line with retention policy.

## 7. Escalation

Password or account issues not resolved by the steps above are logged in the Service Desk queue **IAM-ACCOUNT** with the employee ID and the exact error or lockout code.
