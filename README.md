# Sudocode

This repository builds the Sudocode books as reading PDFs, KDP and Lulu
paperbacks, and EPUBs. The manuscripts live in two Obsidian vaults maintained by
The Dynamic Linker.

| Edition | Prefix | Vault | Preview |
| --- | --- | --- | --- |
| Volume 1: 0 | `/` | [The Book of Roots](https://github.com/thedynamiclinker/the-book-of-roots) | `make` |
| Volume 10: 1 | `/usr` | [The Book of Users](https://github.com/thedynamiclinker/the-book-of-users) | `make VOLUME=1` |

The Book of Roots follows the root story through `/root/bin/sleep`, reboots, and
ends at the creation shell under `/boot/this`. The second volume prints additions
from The Book of Users anywhere in the filesystem.

Run `make kdp`, `make lulu`, or `make ebook` to release The Book of Roots. Use
the `root-` or `user-` prefix to choose a volume explicitly. The paperback
targets default to 7 × 10 inches.

`make clone` mounts the vaults at `mnt/root` and `mnt/user`. `make pull` clones
any missing vault and updates both by fast-forward. Book builds run that update
automatically. Your Git credentials need access to both private repositories.
Edit the manuscripts in separate vault checkouts and open those checkouts in
Obsidian to publish them.

See [the build guide](src/BUILD.md) for output paths, release targets, and
dependencies.
