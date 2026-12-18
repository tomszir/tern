# Migrations

One-time changes for systems and accounts that already exist. How they run and how to write one: [docs/updates.md](../docs/updates.md#migrations).

- `system/NAME.sh`: once per system, as root, during `tern update`.
- `user/NAME.sh`: once per account, as that user, at login and after `tern update`.
