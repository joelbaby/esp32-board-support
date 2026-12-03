# Direct integration

Use an isolated checkout of XiaoZhi revision
4de00aed740595a8713b01f8332b9b2cf30685bc. Use the already installed
ESP-IDF 9a97f6c54ec638111ce55cd36581b3c192f15207, its pinned submodules,
RISC-V GCC 15.2.0 (esp-15.2.0_20251204) and Component Manager 3.1.2.
No installer here downloads SDKs, packages or modules.

From this repository, with XIAOZHI pointing to that checkout:

    python3 tools/install_xiaozhi.py "$XIAOZHI" --target esp32c3 --part board

Hardware is full-duplex shared 24 kHz I2S BCLK2/WS1/speaker DIN3/mic SD8;
SSD1306 128×64 at 0x3c, SDA20/SCL10 at 400 kHz without mirroring; BOOT9.
An absent or failed OLED uses NoDisplay. BOOT click while starting enters
provisioning; otherwise it invokes the optional selected display recovery hook
then toggles chat. Five-second long press enters provisioning independently.

Supported pin remapping uses an explicit JSON map, for example
--pins '{"DISPLAY_SDA_PIN":4}'. Only the descriptor's enumerated GPIOs are allowed,
all assigned signals must remain distinct, and BOOT9 cannot be remapped.
This changes physical wiring requirements. It adds no driver or board family.
The receipt records the resulting pins; removal refuses changes made after install.

The default hardware install does not choose automatic-update policy.
For the new C3 profile, separately install the generic pinned-base compatibility:

    python3 tools/install_xiaozhi.py "$XIAOZHI" --target esp32c3 --part update-policy

This generic integration also supports --target esp32s3 without installing any board.
It declares XIAOZHI_DISABLE_AUTOMATIC_FIRMWARE_UPDATE, default off,
and guards only the automatic installation call. Select these profile settings
at the end of sdkconfig.defaults.esp32c3 (target defaults override generic defaults):

    CONFIG_ESP_WIFI_STATIC_RX_BUFFER_NUM=4
    CONFIG_ESP_WIFI_DYNAMIC_RX_BUFFER_NUM=8
    CONFIG_ESP_WIFI_RX_BA_WIN=4
    CONFIG_XIAOZHI_DISABLE_AUTOMATIC_FIRMWARE_UPDATE=y

Discovery, server configuration, version-valid marking, activation, and explicit
manual upgrade remain available. The hardware descriptor does not select this policy.

This profile uses plain NoAudioCodecDuplex: it has no microphone bypass/DC/fixed/AGC
experiment controls. The pinned native runtime queues 20 ordinary compressed packets
and two waiting decoded PCM frames. It is distinct from the original custom profile
with its documented 60-packet queue and microphone experiments. Willow qualification
and its smaller waiting-frame/scratch profile are separate.

For Faces, install the compatible Faces owner's tools/apply_xiaozhi.py with
--target esp32c3 --canonical-board after board installation. Faces owns visibility,
contrast-127 recovery, renderer/assets and preview actions. It does not install
another board. No Sounds dependency is introduced.

Use the appropriate separately declared component lock and normal offline Component
Manager verification. A changed lock must be reviewed before compilation; never
rewrite a lock simply to accept a new package. The normal upstream build command is:

    python3 scripts/build.py pocket-c3 --name pocket-c3-4mb --language en-US --wake-word hiesp

The common Firmware Builder uses the same installation/build entry points and adds
strict acquisition, lock, selected-pin and effective-configuration verification.
Development consumer pins and their build receipts are published only after review.

Remove in reverse order: update-policy, Faces (its --canonical-board --remove),
then board (--part board --remove). Removal validates exact installed bytes and
refuses overlap/user modifications. Preserve original installation receipts.

## Independent native add-ons

The canonical native C3 supports all Faces/Sounds/Willow subsets. Board wiring
and partition configuration are identical for all of them. Install this board,
then selected Faces through its `--canonical-board` option, then selected Shared
Playback/Sounds through their `--target esp32c3` entry point, then an optional
private producer through its owner. Select the separate `update-policy` integration
last. Every overlap must match a recorded before/after transition; installation
order is documented composition, not a requirement to select an omitted feature.

The update-policy patch accepts the recorded canonical registration states even
when another owner appends a Kconfig menu. Full-file before/after hashes remain
mandatory. Remove in reverse order; removing a prerequisite while a dependent
layer remains installed is refused. Public none/F/S/FS consumers neither acquire
nor inspect a private owner. Private integration declarations belong to that owner.

The playback profile exception is explicit: 20 compressed packets and two waiting
PCM frames, or one frame with the compatible private compressed producer and
720-byte conversion scratch. Hardware, Wi-Fi RX 4/8/4, activation, partitions,
NoDisplay handling and independent five-second provisioning remain invariant.
