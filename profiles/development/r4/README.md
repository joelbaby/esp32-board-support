# R4 canonical C3 development consumers

These four public profiles use exact ordinary Builder locks. They are local
review candidates until the architect releases dependency-first draft publication.
No fetchability is claimed before that delivery. Historical issued files and R3
consumers are unchanged. `inputs.json` names exact source and Builder identities.

Use Builder `59f2596da3242b531596891c0ee3ebcdbad74ec6` from
https://github.com/joelbaby/esp32-firmware-builder and the esp32-board-support consumer commit
recorded in the reviewed delivery graph. After approved draft publication:

```sh
git clone https://github.com/joelbaby/esp32-firmware-builder.git builder
git -C builder checkout 59f2596da3242b531596891c0ee3ebcdbad74ec6
cd builder
python3 -m firmware_builder plan /path/to/esp32-board-support/profiles/development/r4/native-c3-sounds.toml
python3 -m firmware_builder assemble /path/to/esp32-board-support/profiles/development/r4/native-c3-sounds.toml --locked --output /path/to/new-assembly
python3 -m firmware_builder verify /path/to/new-assembly
```

For compilation activate the already installed pinned SDK and RISC-V compiler,
then use ordinary `build PROFILE --locked --output NEW_OUTPUT --managed-components
VERIFIED_COMPONENTS`. Keep normal Component Manager verification enabled and do
not refresh issued locks implicitly. Local exact-Git `--source ROLE=CHECKOUT`
inputs are an explicit supported acquisition option; the lock still binds commits.
SDK/packages/toolchains are separate prerequisites, not bundled or bootstrapped.

Canonical C3 is 4 MiB/no PSRAM, plain 24 kHz duplex codec, fixed GPIOs/4m partitions,
native hiesp, Wi-Fi RX 4/8/4 and independent five-second provisioning. The profile
selects effective automatic-install opt-out while retaining OTA discovery,
configuration, activation and manual updates. Playback is 20 compressed packets,
two waiting PCM frames without Willow or one plus 720-byte scratch with Willow.
No module changes hardware. Omitted private sources are never probed.

Direct integration without Builder is documented in the selected owner guides;
install board, optional Faces, Shared Playback once, optional Sounds, optional
private owner, then selected update policy. Remove in reverse order. Compilation
and host tests do not qualify physical audio, wake, heap or provider behavior.
No R5 work, tag/archive/binary distribution, merge or promotion is authorized here.
