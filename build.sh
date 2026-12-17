#!/bin/sh
# Builds dinput.dll (SpecularKeep + PngShots) for stbc.exe.
# Needs zig 0.17.1 (pip install ziglang==0.17.1, then use "python3 -m ziglang" in place of "zig").
set -e
zig cc -target x86-windows-gnu -O2 -fno-builtin -c SpecularKeep.c -o sk.o
zig cc -target x86-windows-gnu -shared -nostdlib -Wl,--entry=DllMain@12 sk.o dinput.def -lkernel32 -o dinput.dll
