# The RT-752's 128 KB of program memory for the emulator: a stand-in that only starts what is behind the loader. mcu752.py firmware.bin mcu.bin
import struct, sys
b = bytearray(b"\xff" * 0x20000); b[0:8] = struct.pack("<II", 0x20004000, 0x08000101); b[0x100:0x110] = struct.pack("<HHHHHHI", 0x4802, 0x6801, 0x468D, 0x6840, 0x4700, 0x46C0, 0x08002000)
f = open(sys.argv[1], "rb").read(); b[0x2000:0x2000 + len(f)] = f; open(sys.argv[2], "wb").write(b)
