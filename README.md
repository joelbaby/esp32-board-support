# ESP32 board support

Draft source integration for the existing Pocket C3 wiring on pinned XiaoZhi 2.6.0.
This is a new composable firmware profile, not an upgrade of another installed image.

The hardware owner provides C3 wiring, 4 MiB flash/no PSRAM, the upstream 4 MiB
partition layout, SSD1306 initialization with graceful display absence, and
five-second BOOT provisioning recovery. No Faces, Sounds, Willow, Fish or Ted
source is needed for the board.

See [direct integration](docs/INTEGRATION.md), [hardware declaration](boards/pocket-c3/board.json)
and [source provenance](PROVENANCE.md). Existing S3 hardware stays upstream.
Physical behavior is not qualified by host tests or firmware compilation.
