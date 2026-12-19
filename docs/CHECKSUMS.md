# Verify your ROM

[Back to patching instructions](../README.md#how-to-patch) · [Patch file SHA-256 checksums](../patches/SHA256SUMS.txt)

Check the original file before patching. If the size or checksum differs, check the version and byte order. Renaming a file does not change its byte order.

| File | Bytes | CRC32 |
| --- | ---: | --- |
| Original `WCW vs the World 64.z64` | 64,110,592 | `A6FFA7A0` |
| v1.1 `WCW vs the World 64 (v1.1).z64` | 64,110,592 | `4834CB06` |
| Rebooked · Normal Progression | 67,108,864 | `2EB2AD99` |
| Rebooked · All Unlocked | 67,108,864 | `EDE71DF0` |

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
dd78b872ec8ffe8f7f1bf5080e282be276f55f1b9b2f6436ef503c50a7aa336e
```

**All Unlocked**

```text
2111211368ee7892cd2544ff1dd2322511cd9346324fa05cb837c74723c69c49
```

All eight patches were applied to the matching source ROM with Floating IPS or xdelta3. Each result matched its edition byte for byte.
