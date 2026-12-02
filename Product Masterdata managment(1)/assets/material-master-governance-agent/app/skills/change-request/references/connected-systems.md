# Connected Systems for Post-Approval Synchronisation

## Overview

After an approved material master change is confirmed by SAP S/4HANA, synchronise the data with the following connected systems.

**IMPORTANT:** This list is a placeholder. The specific connected systems, their integration endpoints and synchronisation methods MUST be confirmed and configured during deployment.

## Systems to Synchronise

| System | Type | Data Scope | Sync Method | Notes |
|--------|------|-----------|-------------|-------|
| SAP EWM | Warehouse Management | Plant/storage location data, weight/dimensions | iDoc / API | Confirm endpoint during deployment |
| SAP TM | Transportation Management | Weight, dimensions, volume, dangerous goods | API | Confirm endpoint during deployment |
| SAP IBP | Integrated Business Planning | MRP parameters, product hierarchy | CIF / API | Confirm scope during deployment |
| SAP Commerce Cloud | E-Commerce Platform | Product descriptions, classifications | API | FERT and HAWA materials only |
| Non-SAP ERP (if applicable) | External ERP | To be defined | To be defined | Confirm during deployment |

## Synchronisation Verification Rules

For each system:
1. Trigger the synchronisation via the registered integration endpoint (MCP tool or API).
2. Wait for a confirmation response from the target system.
3. If no confirmation is received within the timeout (default: 30 seconds), classify as SYNC_PENDING.
4. If the system returns an error, classify as SYNC_FAILED.
5. NEVER classify as SYNC_SUCCESS without a positive confirmation response.

## Synchronisation Status Codes

| Status | Meaning |
|--------|---------|
| SYNC_SUCCESS | Target system confirmed receipt and processing |
| SYNC_FAILED | Target system returned an error |
| SYNC_PENDING | No response received within timeout — investigate manually |
| SYNC_SKIPPED | System not in scope for this material type |
| SYNC_NOT_CONFIGURED | System endpoint not yet configured — governance gap |
