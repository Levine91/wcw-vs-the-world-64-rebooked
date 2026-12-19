# Verify your ROM

[Back to patching instructions](../README.md#how-to-patch) · [Patch file SHA-256 checksums](../patches/SHA256SUMS.txt)

Check the original file before patching. If the size or checksum differs, check the version and byte order. Renaming a file does not change its byte order.

| File | Bytes | CRC32 |
| --- | ---: | --- |
| Original `WCW vs the World 64.z64` | 64,110,592 | `A6FFA7A0` |
| v1.1 `WCW vs the World 64 (v1.1).z64` | 64,110,592 | `4834CB06` |
| Rebooked · Normal Progression | 67,108,864 | `1784F6A4` |
| Rebooked · All Unlocked | 67,108,864 | `D4D146CD` |

## SHA-256

**Original**

```text
b6bc1c0c17ca66e18f3214e9189f4fb40ce3b3341852d34dc1a226a746d29f93
```

**v1.1 source**

```text
a8c698d940b97d96f679f7c4cb61cb36d9e47096524f44f245adccac25271800
```

**Normal Progression**

```text
1ea7523d14fad7d5846b44415efe3b3144a7dda1961ced2891f99ec35a8d7ad9
```

**All Unlocked**

```text
34a77cf6503b1b3b6dca8ce4aaf11fae334a9ba7a2a67dfba1309f3af5a5db0b
```

All eight patches were applied to the matching source ROM with Floating IPS or xdelta3. Each result matched its edition byte for byte.
