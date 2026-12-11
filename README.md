# Sudocode

This repository builds the Sudocode books for PDF, EPUB, and KDP. The manuscripts
live in two Obsidian vaults maintained by The Dynamic Linker.

| Volume | Prefix | Vault | Build |
| --- | --- | --- | --- |
| 0 | `/` | [The Book of Roots](https://github.com/thedynamiclinker/the-book-of-roots) | `make short` |
| 1 | `/usr` | [The Book of Users](https://github.com/thedynamiclinker/the-book-of-users) | `make VOLUME=1` |

Vol 0 follows the root story through `/root/bin/sleep`, reboots, and ends
at the creation shell under `/boot/this`. Vol 1 prints the notes added by
The Book of Users anywhere in the filesystem.

`make clone` mounts the vaults at `mnt/root` and `mnt/user`. `make pull` clones
any missing vault and updates both by fast-forward. Book builds run that update
automatically. Your Git credentials need access to both private repositories.
Edit the manuscripts in separate vault checkouts and open those checkouts in
Obsidian to publish them.

See [the build guide](src/BUILD.md) for output paths, release targets, and
dependencies.
