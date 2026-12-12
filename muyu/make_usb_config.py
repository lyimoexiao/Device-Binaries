"""Regenerate the muyu USB configuration driver from the matching vendor image."""

from hashlib import sha256
from pathlib import Path


SOURCE_SHA256 = "66b50ce667f6969b8d97c2770fa697a382044b251b47d4b4fd98654a5f329283"
DRIVER = Path(__file__).resolve().parent / "QcomPkg/Drivers/UsbConfigDxe"


def make_driver(source: bytes) -> bytes:
    if sha256(source).hexdigest() != SOURCE_SHA256:
        raise ValueError("Unexpected muyu UsbConfigDxe revision")
    image = bytearray(source)
    changes = (
        ("Keep the existing loopback stop callback disabled", 0x18AC, "fd7bbfa9", "c0035fd6"),
        ("Preserve the existing IOMMU handoff", 0x565C, "a8010034", "0d000014"),
        ("Enable controller startup on Type-C attach", 0xF713, "00", "01"),
        ("Keep dual-role detection armed after DFP", 0x7A24, "e8031f2a", "28008052"),
        ("Start the peripheral on UFP and retain dual-role detection", 0x7A84, "e8031f2a", "28008052"),
    )
    for reason, offset, before, after in changes:
        expected = bytes.fromhex(before)
        replacement = bytes.fromhex(after)
        region = slice(offset, offset + len(expected))
        if image[region] != expected or len(expected) != len(replacement):
            raise ValueError(f"Unexpected bytes at {offset:#x} for {reason}")
        image[region] = replacement
    return bytes(image)


if __name__ == "__main__":
    result = make_driver((DRIVER / "UsbConfigDxe.efi").read_bytes())
    (DRIVER / "UsbConfigDxe.patched.efi").write_bytes(result)
    print(sha256(result).hexdigest())
