# Public source provenance and intended history

Only source, human integration guidance, tests and exact component-lock metadata
belong in this repository. No workspace history, monolithic baseline patch, build
artifacts, private modules/assets, recordings or credentials are included.

- The board's plain duplex codec and graceful I2C/panel initialization derive from
  joelbaby/esp32-local-sounds, revision
  6270eaa0037c34673bbce11813e8b4e12c5080ce, files
  examples/pocket-c3/{config.h,config.json,pocket_sounds_c3.cc}.
  Applicable implementation copyright/permission notices are retained in LICENSE
  and LICENSES/Sounds-Implementation-MIT.txt. The latter preserves the complete MIT
  grant from that revision, excluding only its unrelated musical-fixture scope
  preamble; no waveform tables or musical fixture material is imported.
  Upstream notices and complete grant remain in LICENSES/XiaoZhi-MIT.txt,
  the path referenced by pocket_c3.cc. Both notice files are installed alongside
  the board in its LICENSES directory and bound by the strict copy inventory.
- Registration/display-initialization and update-policy patches are narrow
  adaptations against public 78/xiaozhi-esp32 revision
  4de00aed740595a8713b01f8332b9b2cf30685bc; exact before/after hashes are in
  integrations/xiaozhi/v2.6.0/patch-files.json.
- The five-second button behavior and optional weak display-recovery callback use
  existing pinned base interfaces. The board owns no feature renderer or action.
- The new installer and tests are source-only integration support. Hardware pin
  overrides remain constrained by the board descriptor and duplicate-pin refusal.

The proposed repository history starts with a sanitized parentless documentation
scaffold, followed by reviewed source and development-consumer draft branches.
This permits draft PRs without treating initial firmware source as maintained.
It imports no history from the source workspace or Sounds.
No remote repository is created by these tools; draft publication requires the
project's source acceptance gate. No binary, archive, tag or runtime promotion is
part of this draft.
