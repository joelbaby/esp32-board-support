# R3 development consumers

Use Builder https://github.com/joelbaby/esp32-firmware-builder.git at
0098ddb76f340994fd0840f8770fb626c8496d79. Its package fingerprint is eeab44eeaea1fccfa28d097692ee27c8275b815fc78c8c14c8a24910965d3533.
All four profiles are development-only. Use the ordinary Builder plan, lock-check,
assemble, build and verify entry points. Locks already exist; do not refresh them
during ordinary builds.

The native-c3/native-c3-faces profiles consume canonical board source ef48675905cecd0264e68b89d767b406b897b073.
Faces-selected profiles consume runtime adapter ff01f771f3706f8cb92fb017e1532e8ffc9e5f1e.
These are exact reviewed local source candidates; remote availability is verified
at draft delivery. No profile uses a fixture revision, sibling override or private
dependency. Native S3 retains upstream hardware and the immutable component locks
shipped by the pinned Builder. C3's explicit component locks are colocated here.

Example after checking out these exact inputs:

    python3 -m firmware_builder plan /path/to/board-support/profiles/development/r3/native-c3.toml
    python3 -m firmware_builder build /path/to/board-support/profiles/development/r3/native-c3.toml --locked --output /new/build/path --managed-components /verified/c3/components
    python3 -m firmware_builder verify /new/build/path

Activate the existing pinned SDK/compiler first. See the board owner's direct
integration guide for hardware, overrides, update policy and explicit differences
from the protected original. The build checks acquired source commits, descriptor,
target, effective configuration, lock stability and partition fit. Without
--source, acquisition uses each exact declared public HTTPS source.

C3 base/Faces software builds passed; S3 base/Faces reuse exact Phase4 input evidence.
No device/cloud acceptance or maintained promotion is implied. C3 Sounds/Willow,
remaining matrix builds and physical acceptance remain separately gated.
