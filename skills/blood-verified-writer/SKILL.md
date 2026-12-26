---
name: blood-verified-writer
description: Save state files (settings, manifests, capsules, receipts) so a concurrent or hostile holder of the file can never cause a silent loss — temp write, fsync, atomic rename, read-back verify, and the rule that a torn or unreadable read counts as loud, never as a pass. Use whenever a Blood tool or agent persists state another process can touch.
---

# Verified Writer

A save is not done when the write call returns. It is done when the value on
disk has been read back and matches. Anything else is a hope, and hopes lose
settings: field measurement behind this skill found a real save path where
another program holding the settings file lost 12 of 12 saves.

## When to Use

- Writing settings, manifests, lockfiles, capsules, or receipts to disk.
- Any file another process (a holder, a sync tool, a second instance) can
  open, hold, or write back while you save.
- Reviewing a save path for silent-loss failure modes.

## Procedure

1. **Write to a temp sibling.** Serialize the full new value to
   `<path>.tmp` in the same directory (same filesystem, so the rename in
   step 3 is atomic). Never write the live path in place.
2. **Flush and fsync the temp file** before closing it.
3. **Rename atomically** over the live path (`os.replace` / `rename(2)`).
4. **Read back and compare.** Parse the live file and require it to equal
   what you intended, including its version/sequence field. A mismatch is a
   LOUD failure: retry the save (bounded attempts), then surface it. Never
   swallow it.
5. **Pre-read before the next save.** If the file's version is older than
   the last value you acknowledged, a stale write-back landed since your
   last save: count it, report it, and let your newer save repair it.
6. **Torn reads are loud.** A read that returns garbage or fails to parse
   may have caught another writer mid-flight. Retry the read a few times;
   if it still cannot be verified, treat it as a detected fault — "cannot
   verify" is an event, never a pass.
7. **Keep a sequence number** (or content hash) in the file. Without a
   version, a stale write-back is indistinguishable from the truth.

## Verified by bench

`build-on-blood/guardian-tools` → `hostile-holder-stress`: a hostile holder
reads the settings file, holds the snapshot 20–200 ms, and writes the stale
bytes back, over 10,000 saves per arm.

- Naive writer (plain write, no read-back): 109 landed stale write-backs,
  0 detected, **109 silent losses**.
- Verified writer (this procedure): 119 landed, 108 detected at checkpoints,
  the rest healed in flight by the writer's own renames before any read
  could see them, **0 silent losses**, file ends with the newest value.

## Gotchas

- A hostile process can always put stale bytes on disk *between* your
  saves. No writer pattern prevents that; this one guarantees you find out
  at your next read and repair loudly. Judge save paths by detection, not
  by the fantasy of prevention.
- fsync the file, and on POSIX also fsync the directory after the rename,
  if the value must survive a crash and not just a hostile holder.
- Read-back must parse, not just exist: a file that is present but torn is
  a failure the naive existence check waves through.
- Ending with the newest value proves nothing by itself — a naive writer
  can get lucky when the holder stops first. The receipt that matters is
  detections vs landed write-backs.
