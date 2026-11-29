# Owner's development policy — 2026-11-29

The owner requests continuing Antopolis / Empire Ants development directly on
`main`. Start from the latest remote `main`, preserve all existing game modes,
missions, artwork, audio, maps, controls and compatible saves, then push verified
changes with a normal fast-forward push. Do not create new feature branches or
pull requests unless the owner requests them or repository protection requires
them. Never force-push or discard newer remote work.

Before publishing, run `make test`, build the actual GBA cartridge, and exercise
the affected gameplay through the existing emulator tools. Check the GitHub
workflow for the exact published commit. Advance the matching-ROM link build
identifier when shared simulation or synchronized controls change. Keep build
artifacts out of source control; provide the verified ROM package to the owner.

Historical branch names can remain after a squash. Compare their content before
trying to merge them again. Update the implementation/verification notes with
the exact source revision and remaining limitations. Report physical-hardware
FPS only when it has actually been measured.
