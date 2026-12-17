/*
 * SpecularKeep - Star Trek: Bridge Commander (stbc.exe, GOG 1.1 code layout)
 *
 * Single-file fix: ObjectClass::ReplaceTexture never replaces a specular map.
 *
 * Stock ReplaceTexture (0x00435F90) loads the new image and walks the model
 * tree (0x0045D340), replacing every image whose file name contains the match
 * string (strstr at 0x0085A160). A match such as "voyager04" also hits
 * "voyager04_specular.tga", so the shape's gloss slot (multi-texture slot 2)
 * and the SpecularPass copy end up holding the new diffuse.
 *
 * This DLL redirects the six strstr calls inside that walk:
 *   - multi-texture slot 2 (gloss/specular, call at 0x0045D552): never
 *     replaced, unless the match string itself names a specular map;
 *   - the other five (texture property, slots 0/1/3/4): an image whose name
 *     contains "_spec" (any case) is skipped, unless the match string itself
 *     contains "_spec".
 * Everything else, including diffuse and glow replacement, is stock.
 *
 * PngShots (same DLL): screenshots are saved as PNG instead of BMP.
 *   - The two calls to the BMP writer (0x00458E40) in the screenshot routine
 *     (0x0071B150, call sites 0x0071B220 and 0x0071B331) go to PngShots_Write,
 *     which takes the same (file name, NiPixelData) arguments.
 *   - The automatic names "ScreenShot%03i.bmp" / "%s/ScreenShot%03i.bmp"
 *     (0x0095C674 / 0x0095C688) become ".png", so the game's numbering checks
 *     the PNG files. A script-supplied name ending in .bmp is saved as .png.
 *   - The pixels are converted with the game's own converter (0x007DEEE0, the
 *     call the BMP writer makes, same 24-bit format), the file is created at
 *     once (so the next number is taken), and the PNG is compressed and
 *     written on a background thread (stb_image_write, public domain).
 *   TGA screenshots (format 0, scripts only) are untouched.
 *
 * Loading: built as dinput.dll (stbc.exe imports DINPUT.dll), forwarding
 * DirectInputCreateEx to the system dinput.dll. The same file also works
 * when loaded as an .asi plugin.
 *
 * Every patch site is checked against the stock bytes first; if any differs,
 * that feature is not installed (the other one is independent).
 * Log: SpecularKeep.log next to this DLL.
 */
#include <windows.h>

/* ---------- CRT pieces needed by stb_image_write (no CRT linked) ---------- */
void *memset(void *d, int c, size_t n) { unsigned char *p = (unsigned char *)d; while (n--) *p++ = (unsigned char)c; return d; }
void *memcpy(void *d, const void *s, size_t n) { unsigned char *p = (unsigned char *)d; const unsigned char *q = (const unsigned char *)s; while (n--) *p++ = *q++; return d; }
void *memmove(void *d, const void *s, size_t n)
{
    unsigned char *p = (unsigned char *)d; const unsigned char *q = (const unsigned char *)s;
    if (p == q || n == 0) return d;
    if (p < q) { while (n--) *p++ = *q++; }
    else { p += n; q += n; while (n--) *--p = *--q; }
    return d;
}
int abs(int v) { return v < 0 ? -v : v; }
int _fltused = 0;

static void HeapFreeIf(void *p) { if (p) HeapFree(GetProcessHeap(), 0, p); }

static void *HeapReallocOrAlloc(void *p, size_t n)
{
    return p ? HeapReAlloc(GetProcessHeap(), 0, p, n) : HeapAlloc(GetProcessHeap(), 0, n);
}

#define STBI_WRITE_NO_STDIO
#define STB_IMAGE_WRITE_STATIC
#define STB_IMAGE_WRITE_IMPLEMENTATION
#define STBIW_MALLOC(sz)      HeapAlloc(GetProcessHeap(), 0, (sz))
#define STBIW_REALLOC(p, sz)  HeapReallocOrAlloc((p), (sz))
#define STBIW_FREE(p)         HeapFreeIf(p)
#define STBIW_MEMMOVE(a, b, n) memmove((a), (b), (n))
#define STBIW_ASSERT(x)       ((void)0)
#include "stb_image_write.h"

#define VA_STRSTR 0x0085A160u
#define SITE_GLOSS 3

static const DWORD kSites[6] = {
    0x0045D417u, /* NiTextureProperty image (incl. SpecularPass copies) */
    0x0045D4C8u, /* multi-texture slot 0 */
    0x0045D512u, /* multi-texture slot 1 */
    0x0045D552u, /* multi-texture slot 2: gloss / specular */
    0x0045D592u, /* multi-texture slot 3 */
    0x0045D5D2u  /* multi-texture slot 4: glow */
};

/* stock strstr entry, checked before patching */
static const BYTE kStrstrHead[7] = {0x8B, 0x4C, 0x24, 0x08, 0x57, 0x53, 0x56};

typedef char *(__cdecl *strstr_t)(const char *, const char *);
typedef HRESULT (WINAPI *DICreateEx_t)(HINSTANCE, DWORD, const void *, void **, void *);

static HMODULE g_self;
static DICreateEx_t g_realCreate;
static volatile LONG g_keptGloss, g_keptNamed;
static int g_installed;

/* ---------- small helpers (no CRT) ---------- */

static int HasSpec(const char *s)
{
    if (!s) return 0;
    for (; *s; ++s) {
        if (s[0] == '_' && (s[1] | 0x20) == 's' && (s[2] | 0x20) == 'p' &&
            (s[3] | 0x20) == 'e' && (s[4] | 0x20) == 'c')
            return 1;
    }
    return 0;
}

static char *AppendStr(char *d, const char *s) { while (*s) *d++ = *s++; *d = 0; return d; }

static char *AppendUInt(char *d, unsigned v)
{
    char t[12]; int n = 0;
    do { t[n++] = (char)('0' + v % 10); v /= 10; } while (v);
    while (n) *d++ = t[--n];
    *d = 0;
    return d;
}

static char *AppendHex(char *d, DWORD v)
{
    static const char hx[] = "0123456789ABCDEF";
    int i;
    d = AppendStr(d, "0x");
    for (i = 7; i >= 0; --i) *d++ = hx[(v >> (i * 4)) & 0xF];
    *d = 0;
    return d;
}

static void LogLine(const char *line, int truncate)
{
    char path[MAX_PATH + 32];
    DWORD n = GetModuleFileNameA(g_self, path, MAX_PATH);
    HANDLE h; DWORD w;
    char *slash = 0, *p;
    OutputDebugStringA(line);
    if (n == 0 || n >= MAX_PATH) return;
    for (p = path; *p; ++p) if (*p == '\\' || *p == '/') slash = p;
    if (!slash) return;
    AppendStr(slash + 1, "SpecularKeep.log");
    h = CreateFileA(path, GENERIC_WRITE, FILE_SHARE_READ | FILE_SHARE_WRITE, 0,
                    truncate ? CREATE_ALWAYS : OPEN_ALWAYS, FILE_ATTRIBUTE_NORMAL, 0);
    if (h == INVALID_HANDLE_VALUE) return;
    SetFilePointer(h, 0, 0, FILE_END);
    WriteFile(h, line, lstrlenA(line), &w, 0);
    CloseHandle(h);
}

static int Readable(DWORD va, DWORD len)
{
    MEMORY_BASIC_INFORMATION mbi;
    if (!VirtualQuery((void *)va, &mbi, sizeof(mbi))) return 0;
    if (mbi.State != MEM_COMMIT) return 0;
    if (mbi.Protect & (PAGE_NOACCESS | PAGE_GUARD)) return 0;
    return (DWORD)mbi.BaseAddress + mbi.RegionSize >= va + len;
}

/* ---------- replacement match functions (cdecl, same as strstr) ---------- */

static char *__cdecl KeepSpec_Named(const char *image, const char *match)
{
    char *r = ((strstr_t)VA_STRSTR)(image, match);
    if (r && HasSpec(image) && !HasSpec(match)) {
        InterlockedIncrement(&g_keptNamed);
        return 0;
    }
    return r;
}

static char *__cdecl KeepSpec_Gloss(const char *image, const char *match)
{
    char *r = ((strstr_t)VA_STRSTR)(image, match);
    if (r && !HasSpec(match)) {
        InterlockedIncrement(&g_keptGloss);
        return 0;
    }
    return r;
}

/* ---------- install ---------- */

static void InstallSpec(void)
{
    char msg[256], *p;
    DWORD i, old;
    BYTE *b;

    if (GetModuleHandleA(0) != (HMODULE)0x00400000) {
        LogLine("SpecularKeep: host is not stbc.exe at 0x400000; not installed.\r\n", 0);
        return;
    }
    if (!Readable(VA_STRSTR, sizeof(kStrstrHead)) ||
        !Readable(kSites[0], kSites[5] + 5 - kSites[0])) {
        LogLine("SpecularKeep: patch area not readable; not installed.\r\n", 0);
        return;
    }
    for (i = 0; i < sizeof(kStrstrHead); ++i) {
        if (((BYTE *)VA_STRSTR)[i] != kStrstrHead[i]) {
            LogLine("SpecularKeep: strstr at 0x0085A160 differs from stock; not installed.\r\n", 0);
            return;
        }
    }
    for (i = 0; i < 6; ++i) {
        b = (BYTE *)kSites[i];
        if (b[0] != 0xE8 || kSites[i] + 5 + *(LONG *)(b + 1) != VA_STRSTR) {
            p = AppendStr(msg, "SpecularKeep: call site ");
            p = AppendHex(p, kSites[i]);
            AppendStr(p, " differs from stock; not installed.\r\n");
            LogLine(msg, 0);
            return;
        }
    }
    if (!VirtualProtect((void *)kSites[0], kSites[5] + 5 - kSites[0], PAGE_EXECUTE_READWRITE, &old)) {
        LogLine("SpecularKeep: VirtualProtect failed; not installed.\r\n", 0);
        return;
    }
    for (i = 0; i < 6; ++i) {
        DWORD target = (i == SITE_GLOSS) ? (DWORD)KeepSpec_Gloss : (DWORD)KeepSpec_Named;
        *(LONG *)(kSites[i] + 1) = (LONG)(target - (kSites[i] + 5));
    }
    VirtualProtect((void *)kSites[0], kSites[5] + 5 - kSites[0], old, &old);
    FlushInstructionCache(GetCurrentProcess(), (void *)kSites[0], kSites[5] + 5 - kSites[0]);
    g_installed = 1;
    LogLine("SpecularKeep: installed (6 sites in the ReplaceTexture walk); specular maps are kept.\r\n", 0);
}

static void Report(void)
{
    char msg[160], *p;
    if (!g_installed) return;
    p = AppendStr(msg, "SpecularKeep: session end, kept ");
    p = AppendUInt(p, (unsigned)g_keptGloss);
    p = AppendStr(p, " gloss-slot and ");
    p = AppendUInt(p, (unsigned)g_keptNamed);
    AppendStr(p, " specular-copy images from ReplaceTexture.\r\n");
    LogLine(msg, 0);
}


/* ---------- PngShots ---------- */

#define VA_BMPWRITE  0x00458E40u
#define VA_CONVERT   0x007DEEE0u
#define VA_NAME_AUTO 0x0095C674u   /* "ScreenShot%03i.bmp" */
#define VA_NAME_DIR  0x0095C688u   /* "%s/ScreenShot%03i.bmp" */

static const DWORD kShotSites[2] = { 0x0071B220u, 0x0071B331u };
static const BYTE kBmpWriteHead[16] = {0x64,0xA1,0x00,0x00,0x00,0x00,0x6A,0xFF,0x68,0xD8,0x34,0x87,0x00,0x50,0x8B,0x44};
static const BYTE kConvertHead[16]  = {0x81,0xEC,0x30,0x04,0x00,0x00,0x53,0x55,0x8B,0xE9,0x33,0xDB,0x56,0x57,0x8B,0x4D};

/* the 24-bit pixel format the BMP writer hands to the converter (B,G,R bytes) */
static const BYTE kFmt24[0x24] = {
    0x00, 0x18, 0x00, 0x00,
    0x00, 0x00, 0xFF, 0x00,   /* R mask 0x00FF0000 */
    0x00, 0xFF, 0x00, 0x00,   /* G mask 0x0000FF00 */
    0xFF, 0x00, 0x00, 0x00,   /* B mask 0x000000FF */
    0x00, 0x00, 0x00, 0x00,   /* A mask 0 */
    0x08, 0x08, 0x08, 0x00, 0x00, 0x00, 0x00, 0x08,
    0x10, 0x08, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00
};

typedef char (__thiscall *Convert_t)(void *img, const void *fmt, unsigned rowBytes, void *dest);

typedef struct {
    HANDLE file;
    BYTE *pix;
    int w, h, stride;
    DWORD t0;
    char name[MAX_PATH];
} ShotJob;

static int g_pngInstalled;
static volatile LONG g_shotsOk, g_shotsFail, g_shotsPending;

static int EndsWithI(const char *s, const char *ext)
{
    int n = lstrlenA(s), m = lstrlenA(ext), i;
    if (n < m) return 0;
    for (i = 0; i < m; ++i)
        if ((s[n - m + i] | 0x20) != (ext[i] | 0x20)) return 0;
    return 1;
}

static void LogShot(const ShotJob *j, int ok, int bytes, const char *why)
{
    char msg[MAX_PATH + 160], *p;
    p = AppendStr(msg, ok ? "PngShots: wrote " : "PngShots: FAILED ");
    p = AppendStr(p, j->name);
    p = AppendStr(p, " (");
    p = AppendUInt(p, (unsigned)j->w);
    p = AppendStr(p, "x");
    p = AppendUInt(p, (unsigned)j->h);
    if (ok) {
        p = AppendStr(p, ", ");
        p = AppendUInt(p, (unsigned)bytes);
        p = AppendStr(p, " bytes, ");
        p = AppendUInt(p, (unsigned)(GetTickCount() - j->t0));
        p = AppendStr(p, " ms)");
    } else {
        p = AppendStr(p, ", ");
        p = AppendStr(p, why);
        p = AppendStr(p, ")");
    }
    AppendStr(p, "\r\n");
    LogLine(msg, 0);
}

static void EncodeAndWrite(ShotJob *j)
{
    int x, y, len = 0, ok = 0;
    unsigned char *png;
    DWORD w = 0;
    /* converter output is B,G,R top-down; PNG wants R,G,B */
    for (y = 0; y < j->h; ++y) {
        BYTE *r = j->pix + (size_t)y * j->stride;
        for (x = 0; x < j->w; ++x, r += 3) { BYTE t = r[0]; r[0] = r[2]; r[2] = t; }
    }
    png = stbi_write_png_to_mem(j->pix, j->stride, j->w, j->h, 3, &len);
    if (png && len > 0 && WriteFile(j->file, png, (DWORD)len, &w, 0) && w == (DWORD)len) ok = 1;
    CloseHandle(j->file);
    if (!ok) DeleteFileA(j->name);
    if (png) HeapFree(GetProcessHeap(), 0, png);
    HeapFree(GetProcessHeap(), 0, j->pix);
    LogShot(j, ok, len, png ? "write error" : "encode error");
    InterlockedIncrement(ok ? &g_shotsOk : &g_shotsFail);
    InterlockedDecrement(&g_shotsPending);
    HeapFree(GetProcessHeap(), 0, j);
}

static DWORD WINAPI ShotThread(LPVOID arg)
{
    SetThreadPriority(GetCurrentThread(), THREAD_PRIORITY_BELOW_NORMAL);
    EncodeAndWrite((ShotJob *)arg);
    return 0;
}

/* same arguments as the BMP writer at 0x00458E40 */
static char __cdecl PngShots_Write(const char *name, void *img)
{
    ShotJob *j;
    HANDLE th;
    int w, h, n;
    if (!name || !img) return 0;
    w = *(int *)((BYTE *)img + 0x0C);
    h = *(int *)((BYTE *)img + 0x10);
    j = (ShotJob *)HeapAlloc(GetProcessHeap(), HEAP_ZERO_MEMORY, sizeof(ShotJob));
    if (!j) return 0;
    j->t0 = GetTickCount();
    j->w = w; j->h = h;
    n = lstrlenA(name);
    if (n + 5 >= MAX_PATH) { HeapFree(GetProcessHeap(), 0, j); return 0; }
    lstrcpyA(j->name, name);
    if (EndsWithI(j->name, ".bmp")) lstrcpyA(j->name + n - 4, ".png");
    else if (!EndsWithI(j->name, ".png")) lstrcatA(j->name, ".png");
    if (w <= 0 || h <= 0 || w > 16384 || h > 16384) {
        LogShot(j, 0, 0, "bad image size");
        HeapFree(GetProcessHeap(), 0, j);
        InterlockedIncrement(&g_shotsFail);
        return 0;
    }
    /* row size exactly as the BMP writer computes it */
    j->stride = w * 3 + ((w & 1) ? 3 : 0);
    j->pix = (BYTE *)HeapAlloc(GetProcessHeap(), 0, (size_t)j->stride * h);
    if (!j->pix) {
        LogShot(j, 0, 0, "out of memory");
        HeapFree(GetProcessHeap(), 0, j);
        InterlockedIncrement(&g_shotsFail);
        return 0;
    }
    if (!((Convert_t)VA_CONVERT)(img, kFmt24, (unsigned)j->stride, j->pix)) {
        LogShot(j, 0, 0, "pixel conversion refused");
        HeapFree(GetProcessHeap(), 0, j->pix);
        HeapFree(GetProcessHeap(), 0, j);
        InterlockedIncrement(&g_shotsFail);
        return 0;
    }
    /* create the file now so the game's numbering skips this name */
    j->file = CreateFileA(j->name, GENERIC_WRITE, FILE_SHARE_READ, 0, CREATE_ALWAYS,
                          FILE_ATTRIBUTE_NORMAL, 0);
    if (j->file == INVALID_HANDLE_VALUE) {
        LogShot(j, 0, 0, "cannot create file");
        HeapFree(GetProcessHeap(), 0, j->pix);
        HeapFree(GetProcessHeap(), 0, j);
        InterlockedIncrement(&g_shotsFail);
        return 0;
    }
    InterlockedIncrement(&g_shotsPending);
    th = CreateThread(0, 0, ShotThread, j, 0, 0);
    if (th) CloseHandle(th);
    else EncodeAndWrite(j);   /* no thread: do it here */
    return 1;
}

static int PatchBmpName(DWORD va)
{
    /* "...ScreenShot%03i.bmp" -> ".png" (same length) */
    char *s = (char *)va;
    int n;
    DWORD old;
    if (!Readable(va, 24)) return 0;
    n = lstrlenA(s);
    if (n < 18 || n > 22 || !EndsWithI(s, "ScreenShot%03i.bmp")) return 0;
    if (!VirtualProtect(s + n - 3, 3, PAGE_READWRITE, &old)) return 0;
    s[n - 3] = 'p'; s[n - 2] = 'n'; s[n - 1] = 'g';
    VirtualProtect(s + n - 3, 3, old, &old);
    return 1;
}

static void InstallPng(void)
{
    char msg[200], *p;
    DWORD i, old;
    BYTE *b;
    if (GetModuleHandleA(0) != (HMODULE)0x00400000) {
        LogLine("PngShots: host is not stbc.exe at 0x400000; not installed.\r\n", 0);
        return;
    }
    if (!Readable(VA_BMPWRITE, 16) || !Readable(VA_CONVERT, 16) ||
        !Readable(kShotSites[0], kShotSites[1] + 5 - kShotSites[0])) {
        LogLine("PngShots: patch area not readable; not installed.\r\n", 0);
        return;
    }
    for (i = 0; i < 16; ++i) {
        if (((BYTE *)VA_BMPWRITE)[i] != kBmpWriteHead[i] || ((BYTE *)VA_CONVERT)[i] != kConvertHead[i]) {
            LogLine("PngShots: BMP writer or pixel converter differs from stock; not installed.\r\n", 0);
            return;
        }
    }
    for (i = 0; i < 2; ++i) {
        b = (BYTE *)kShotSites[i];
        if (b[0] != 0xE8 || kShotSites[i] + 5 + *(LONG *)(b + 1) != VA_BMPWRITE) {
            p = AppendStr(msg, "PngShots: call site ");
            p = AppendHex(p, kShotSites[i]);
            AppendStr(p, " differs from stock; not installed.\r\n");
            LogLine(msg, 0);
            return;
        }
    }
    if (!Readable(VA_NAME_AUTO, 20) || !EndsWithI((char *)VA_NAME_AUTO, "ScreenShot%03i.bmp") ||
        !Readable(VA_NAME_DIR, 24) || !EndsWithI((char *)VA_NAME_DIR, "ScreenShot%03i.bmp")) {
        LogLine("PngShots: screenshot name strings differ from stock; not installed.\r\n", 0);
        return;
    }
    if (!VirtualProtect((void *)kShotSites[0], kShotSites[1] + 5 - kShotSites[0], PAGE_EXECUTE_READWRITE, &old)) {
        LogLine("PngShots: VirtualProtect failed; not installed.\r\n", 0);
        return;
    }
    for (i = 0; i < 2; ++i)
        *(LONG *)(kShotSites[i] + 1) = (LONG)((DWORD)PngShots_Write - (kShotSites[i] + 5));
    VirtualProtect((void *)kShotSites[0], kShotSites[1] + 5 - kShotSites[0], old, &old);
    FlushInstructionCache(GetCurrentProcess(), (void *)kShotSites[0], kShotSites[1] + 5 - kShotSites[0]);
    if (!PatchBmpName(VA_NAME_AUTO) || !PatchBmpName(VA_NAME_DIR))
        LogLine("PngShots: could not rename the .bmp name strings (files still PNG, numbering may reuse names).\r\n", 0);
    g_pngInstalled = 1;
    LogLine("PngShots: installed (2 BMP writer calls, 2 name strings); screenshots are saved as PNG.\r\n", 0);
}

static void ReportPng(void)
{
    char msg[160], *p;
    if (!g_pngInstalled) return;
    p = AppendStr(msg, "PngShots: session end, ");
    p = AppendUInt(p, (unsigned)g_shotsOk);
    p = AppendStr(p, " PNG screenshots written, ");
    p = AppendUInt(p, (unsigned)g_shotsFail);
    p = AppendStr(p, " failed, ");
    p = AppendUInt(p, (unsigned)g_shotsPending);
    AppendStr(p, " still encoding at exit.\r\n");
    LogLine(msg, 0);
}

/* ---------- DirectInput forwarder ---------- */

HRESULT WINAPI DirectInputCreateEx(HINSTANCE hinst, DWORD ver, const void *riid,
                                   void **out, void *outer)
{
    if (!g_realCreate) {
        char path[MAX_PATH + 16];
        UINT n = GetSystemDirectoryA(path, MAX_PATH);
        HMODULE m;
        if (n == 0 || n >= MAX_PATH) return E_FAIL;
        AppendStr(path + n, "\\dinput.dll");
        m = LoadLibraryA(path);
        if (!m) return E_FAIL;
        g_realCreate = (DICreateEx_t)GetProcAddress(m, "DirectInputCreateEx");
        if (!g_realCreate) return E_FAIL;
    }
    return g_realCreate(hinst, ver, riid, out, outer);
}

BOOL WINAPI DllMain(HINSTANCE inst, DWORD reason, LPVOID reserved)
{
    (void)reserved;
    if (reason == DLL_PROCESS_ATTACH) {
        g_self = inst;
        DisableThreadLibraryCalls(inst);
        LogLine("dinput.dll: SpecularKeep + PngShots (2026-12-12)\r\n", 1);
        InstallSpec();
        InstallPng();
    } else if (reason == DLL_PROCESS_DETACH) {
        Report();
        ReportPng();
    }
    return TRUE;
}
