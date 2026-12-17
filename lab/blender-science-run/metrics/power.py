"""Read this Mac's power without sudo: whole-machine watts (SMC key PSTR) and chip energy counters (IOReport).
Read-only. `python3 power.py` prints one 1 s reading."""
import ctypes as C, struct, time
cf = C.CDLL("/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation")
iok = C.CDLL("/System/Library/Frameworks/IOKit.framework/IOKit")
V = C.c_void_p
def sig(f, res, *args): f.restype = res; f.argtypes = args; return f
mkstr = sig(cf.CFStringCreateWithCString, V, V, C.c_char_p, C.c_uint32)
getstr = sig(cf.CFStringGetCString, C.c_bool, V, C.c_char_p, C.c_long, C.c_uint32)
dget = sig(cf.CFDictionaryGetValue, V, V, V); acount = sig(cf.CFArrayGetCount, C.c_long, V)
aget = sig(cf.CFArrayGetValueAtIndex, V, V, C.c_long); rel = sig(cf.CFRelease, None, V)
U8 = 0x08000100
s = lambda t: mkstr(None, t.encode(), U8)
def txt(p):
    b = C.create_string_buffer(256)
    return b.value.decode() if p and getstr(p, b, 256, U8) else ""


class Chip:
    """Joules used by the chip's parts between two calls."""
    def __init__(self):
        r = C.CDLL("/usr/lib/libIOReport.dylib")
        self.chans = sig(r.IOReportCopyChannelsInGroup, V, V, V, C.c_uint64, C.c_uint64, C.c_uint64)(s("Energy Model"), None, 0, 0, 0)
        self.subbed = V()
        mut = sig(cf.CFDictionaryCreateMutableCopy, V, V, C.c_long, V)(None, 0, self.chans)
        self.sub = sig(r.IOReportCreateSubscription, V, V, V, C.POINTER(V), C.c_uint64, V)(None, mut, C.byref(self.subbed), 0, None)
        self._samp = sig(r.IOReportCreateSamples, V, V, V, V)
        self._delta = sig(r.IOReportCreateSamplesDelta, V, V, V, V)
        self._name = sig(r.IOReportChannelGetChannelName, V, V); self._unit = sig(r.IOReportChannelGetUnitLabel, V, V)
        self._val = sig(r.IOReportSimpleGetIntegerValue, C.c_int64, V, C.c_int)
        self.key = s("IOReportChannels"); self.last = self._samp(self.sub, self.subbed, None)

    def read(self):
        new = self._samp(self.sub, self.subbed, None); d = self._delta(self.last, new, None); out = {}
        arr = dget(d, self.key)
        for i in range(acount(arr)):
            ch = aget(arr, i); u = {"mJ": 1e-3, "uJ": 1e-6, "nJ": 1e-9}.get(txt(self._unit(ch)).strip())
            if u: out[txt(self._name(ch))] = self._val(ch, 0) * u
        rel(d); rel(self.last); self.last = new
        return out


class SMC:
    """Whole-machine watts."""
    def __init__(self):
        m = sig(iok.IOServiceMatching, V, C.c_char_p)(b"AppleSMC")
        srv = sig(iok.IOServiceGetMatchingService, C.c_uint32, C.c_uint32, V)(0, m)
        self.c = C.c_uint32(); task = C.c_uint32.in_dll(C.CDLL(None), "mach_task_self_")
        e = sig(iok.IOServiceOpen, C.c_int, C.c_uint32, C.c_uint32, C.c_uint32, C.POINTER(C.c_uint32))(srv, task, 0, C.byref(self.c))
        assert e == 0, e
        self.call = sig(iok.IOConnectCallStructMethod, C.c_int, C.c_uint32, C.c_uint32, V, C.c_size_t, V, C.POINTER(C.c_size_t))

    def _go(self, key, cmd, size=0):
        b = bytearray(80); struct.pack_into("<I", b, 0, int.from_bytes(key.encode(), "big"))
        struct.pack_into("<I", b, 28, size); b[42] = cmd
        i = (C.c_char * 80).from_buffer(b); o = C.create_string_buffer(80); n = C.c_size_t(80)
        e = self.call(self.c, 2, C.byref(i), 80, o, C.byref(n)); assert e == 0, e
        return o.raw

    def watts(self, key="PSTR"):
        size = struct.unpack_from("<I", self._go(key, 9), 28)[0]
        return struct.unpack_from("<f", self._go(key, 5, size), 48)[0]


if __name__ == "__main__":
    c, m = Chip(), SMC(); time.sleep(1); r = c.read()
    print("whole Mac W", round(m.watts(), 1)); print({k: round(v, 2) for k, v in r.items() if v > .02})
