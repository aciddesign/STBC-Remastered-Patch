# dinput.dll: SpecularKeep + PngShots (source)

Source for the `dinput.dll` uploaded to this branch (30,208 bytes,
SHA-256 `1dd3d81652c1e258038e0f3034aba93aa4597dcfd812f497f024faa037507674`).
Rebuilding with `build.sh` gives a DLL whose `.text` section is byte-identical to it.

## Files
- `SpecularKeep.c`: the whole DLL (both features, loader, install checks, log).
- `dinput.def`: export `DirectInputCreateEx` (stdcall @20), forwarded to the system `dinput.dll`.
- `stb_image_write.h`: stb_image_write v1.19 (public domain, Sean Barrett), used for PNG encoding.
- `build.sh`: zig 0.17.1 build (`-target x86-windows-gnu`, no CRT, kernel32 only).

## What it does
stbc.exe imports only `DINPUT.dll!DirectInputCreateEx`; this DLL exports it, forwards to
`<system dir>\dinput.dll` (SysWOW64 under WOW64), and installs two independent patches from
`DllMain`. Each patch checks the original bytes first and is skipped (logged) on any mismatch.
Log: `SpecularKeep.log` next to the DLL, truncated each launch.

### SpecularKeep
`ObjectClass_ReplaceTexture` (0x435F90) walks the model (0x45D340) and replaces every image whose
file name contains the match string (`strstr` at 0x85A160). A match like "voyager04" also hits
"voyager04_specular.tga", so the gloss slot and the SpecularPass copy get the new diffuse.
The six `call 0x85A160` sites in the walk are redirected:
- 0x45D552 (multi-texture slot 2, gloss/specular) -> `KeepSpec_Gloss`: no match unless the match
  string contains "_spec" (any case).
- 0x45D417 (NiTextureProperty), 0x45D4C8 / 0x45D512 / 0x45D592 / 0x45D5D2 (slots 0, 1, 3, 4)
  -> `KeepSpec_Named`: an image named "*_spec*" is skipped unless the match string contains "_spec".

### PngShots
- The two calls to the BMP writer (0x458E40) in the screenshot routine 0x71B150 (call sites
  0x71B220 and 0x71B331) go to `PngShots_Write(name, NiPixelData*)`.
- Auto names "ScreenShot%03i.bmp" / "%s/ScreenShot%03i.bmp" (0x95C674 / 0x95C688) become ".png";
  a script-supplied ".bmp" name is saved as ".png".
- Pixels are converted with the game's own converter (0x7DEEE0, same 24-bit format the BMP writer
  uses); the file is created at once (so the next number is taken) and encoded on a
  below-normal-priority thread (synchronous if CreateThread fails).

Addresses are for the GOG 1.1 code layout; QoL 2.47.x leaves these sites unchanged.
