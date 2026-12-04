"""Load an instrument file (.nki) into Kontakt with nobody at the mouse, and keep the result.

Kontakt has no way to be told "load this file" from outside. What it does accept is a file dropped on its window.
So: open Kontakt's own window (parked off the screen), hand it the file exactly as a drag from the file explorer would,
close the window, and save Kontakt's state. From then on that saved state loads silently, with no window at all.

  python kload.py "<path to .nki>" <name>      ->  ../patches/<name>.kstate

Windows only. The drop is made on Kontakt's own window thread through a message hook, because a window may only be
talked to from the thread that owns it.
"""
import ctypes
import os
import sys
import threading
import time
from ctypes import wintypes as W

import numpy as np
from pedalboard import load_plugin

KONTAKT = r"C:\Program Files\Common Files\VST3\Kontakt 8.vst3"
HERE = os.path.dirname(os.path.abspath(__file__))
PATCHES = os.path.join(HERE, '..', 'patches')

user32 = ctypes.WinDLL('user32', use_last_error=True)
kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
ole32 = ctypes.WinDLL('ole32')
shell32 = ctypes.WinDLL('shell32')

LRESULT = ctypes.c_ssize_t
WNDENUMPROC = ctypes.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)
HOOKPROC = ctypes.WINFUNCTYPE(LRESULT, ctypes.c_int, W.WPARAM, W.LPARAM)
user32.GetPropW.restype = ctypes.c_void_p
user32.GetPropW.argtypes = [W.HWND, W.LPCWSTR]
user32.SetWindowsHookExW.restype = ctypes.c_void_p
user32.SetWindowsHookExW.argtypes = [ctypes.c_int, HOOKPROC, ctypes.c_void_p, W.DWORD]
user32.CallNextHookEx.restype = LRESULT
user32.CallNextHookEx.argtypes = [ctypes.c_void_p, ctypes.c_int, W.WPARAM, W.LPARAM]
user32.UnhookWindowsHookEx.argtypes = [ctypes.c_void_p]
user32.EnumWindows.argtypes = [WNDENUMPROC, W.LPARAM]
user32.EnumChildWindows.argtypes = [W.HWND, WNDENUMPROC, W.LPARAM]
user32.PostThreadMessageW.argtypes = [W.DWORD, W.UINT, W.WPARAM, W.LPARAM]
user32.SetWindowPos.argtypes = [W.HWND, W.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, W.UINT]
shell32.SHCreateItemFromParsingName.argtypes = [W.LPCWSTR, ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p)]
shell32.SHCreateItemFromParsingName.restype = ctypes.c_long

WH_GETMESSAGE = 3
TRIGGER = 0x8000 + 77          # WM_APP + 77


class GUID(ctypes.Structure):
    _fields_ = [('a', W.DWORD), ('b', W.WORD), ('c', W.WORD), ('d', ctypes.c_ubyte * 8)]


class POINTL(ctypes.Structure):
    _fields_ = [('x', ctypes.c_long), ('y', ctypes.c_long)]


def guid(s):
    g = GUID()
    ole32.CLSIDFromString(ctypes.c_wchar_p(s), ctypes.byref(g))
    return g


IID_IShellItem = guid('{43826D1E-E718-42EE-BC55-A1E261C37BFE}')
IID_IDataObject = guid('{0000010E-0000-0000-C000-000000000046}')
BHID_DataObject = guid('{B8C0BD9F-ED24-455C-83E6-D5390C4FE8C4}')


def method(ptr, index, restype, *argtypes):
    """Method number `index` of a COM object, callable."""
    vtbl = ctypes.cast(ctypes.cast(ptr, ctypes.POINTER(ctypes.c_void_p))[0], ctypes.POINTER(ctypes.c_void_p))
    return ctypes.WINFUNCTYPE(restype, ctypes.c_void_p, *argtypes)(vtbl[index])


def pump(seconds):
    """Let Kontakt get on with its own housekeeping for a while. It finishes loading and starting up through messages to
    the program that hosts it; a script that just sleeps never delivers them, and Kontakt then plays silence."""
    msg = W.MSG()
    end = time.time() + seconds
    while time.time() < end:
        while user32.PeekMessageW(ctypes.byref(msg), None, 0, 0, 1):
            user32.TranslateMessage(ctypes.byref(msg))
            user32.DispatchMessageW(ctypes.byref(msg))
        time.sleep(0.01)


def ready(plugin, sample_rate=48000, buffer_size=512, wait=14.0):
    """Get a Kontakt that has just been given a state to the point where it sounds. After this, render with reset=False
    at the same sample rate and buffer size: a reset sends Kontakt back to silence until it has been pumped again."""
    plugin([], duration=0.2, sample_rate=sample_rate, num_channels=2, buffer_size=buffer_size, reset=True)
    pump(wait)


def open_patch(name, sample_rate=48000, buffer_size=512):
    """A silent Kontakt with a saved instrument in it, ready to render."""
    plugin = load_plugin(KONTAKT)
    with open(os.path.join(PATCHES, name + '.kstate'), 'rb') as f:
        plugin.raw_state = f.read()
    ready(plugin, sample_rate, buffer_size)
    return plugin


def windows_of_this_process():
    pid = kernel32.GetCurrentProcessId()
    tops = []

    def top(h, _):
        p = W.DWORD()
        user32.GetWindowThreadProcessId(h, ctypes.byref(p))
        if p.value == pid and user32.IsWindowVisible(h):
            tops.append(h)
        return True
    user32.EnumWindows(WNDENUMPROC(top), 0)
    out = []
    for t in tops:
        out.append(t)

        def child(h, _):
            out.append(h)
            return True
        user32.EnumChildWindows(t, WNDENUMPROC(child), 0)
    return tops, out


def describe(h):
    cls = ctypes.create_unicode_buffer(128)
    user32.GetClassNameW(h, cls, 128)
    title = ctypes.create_unicode_buffer(128)
    user32.GetWindowTextW(h, title, 128)
    r = W.RECT()
    user32.GetWindowRect(h, ctypes.byref(r))
    return '%s "%s" %dx%d drop=%s' % (cls.value, title.value, r.right - r.left, r.bottom - r.top, bool(user32.GetPropW(h, 'OleDropTargetInterface')))


def snap(hwnd, path):
    """A picture of one window, whether or not it is on the screen (to read an instrument's panel and key colours)."""
    import site
    sys.path.append(site.getusersitepackages())
    from PIL import Image
    gdi = ctypes.WinDLL('gdi32')
    user32.GetWindowDC.restype = ctypes.c_void_p
    user32.GetWindowDC.argtypes = [W.HWND]
    gdi.CreateCompatibleDC.restype = ctypes.c_void_p
    gdi.CreateCompatibleDC.argtypes = [ctypes.c_void_p]
    gdi.CreateCompatibleBitmap.restype = ctypes.c_void_p
    gdi.CreateCompatibleBitmap.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
    gdi.SelectObject.restype = ctypes.c_void_p
    gdi.SelectObject.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    user32.PrintWindow.argtypes = [W.HWND, ctypes.c_void_p, W.UINT]
    gdi.GetDIBits.argtypes = [ctypes.c_void_p, ctypes.c_void_p, W.UINT, W.UINT, ctypes.c_void_p, ctypes.c_void_p, W.UINT]

    class BIH(ctypes.Structure):
        _fields_ = [('biSize', W.DWORD), ('biWidth', ctypes.c_long), ('biHeight', ctypes.c_long), ('biPlanes', W.WORD), ('biBitCount', W.WORD),
                    ('biCompression', W.DWORD), ('biSizeImage', W.DWORD), ('a', ctypes.c_long), ('b', ctypes.c_long), ('c', W.DWORD), ('d', W.DWORD)]
    r = W.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(r))
    w, h = r.right - r.left, r.bottom - r.top
    wdc = user32.GetWindowDC(hwnd)
    mdc = gdi.CreateCompatibleDC(wdc)
    bm = gdi.CreateCompatibleBitmap(wdc, w, h)
    gdi.SelectObject(mdc, bm)
    user32.PrintWindow(hwnd, mdc, 2)
    bi = BIH()
    bi.biSize, bi.biWidth, bi.biHeight, bi.biPlanes, bi.biBitCount = ctypes.sizeof(BIH), w, -h, 1, 32
    buf = ctypes.create_string_buffer(w * h * 4)
    gdi.GetDIBits(mdc, bm, 0, h, buf, ctypes.byref(bi), 0)
    Image.frombuffer('RGB', (w, h), buf, 'raw', 'BGRX', 0, 1).save(path)


def drop_file(target_hwnd, path, log):
    """Must run on the thread that owns target_hwnd."""
    item = ctypes.c_void_p()
    hr = shell32.SHCreateItemFromParsingName(path, None, ctypes.byref(IID_IShellItem), ctypes.byref(item))
    if hr or not item:
        log.append('no shell item, hr=%08x' % (hr & 0xffffffff))
        return False
    data = ctypes.c_void_p()
    hr = method(item, 3, ctypes.c_long, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p))(
        item, None, ctypes.byref(BHID_DataObject), ctypes.byref(IID_IDataObject), ctypes.byref(data))
    if hr or not data:
        log.append('no data object, hr=%08x' % (hr & 0xffffffff))
        return False
    target = ctypes.c_void_p(user32.GetPropW(target_hwnd, 'OleDropTargetInterface'))
    r = W.RECT()
    user32.GetWindowRect(target_hwnd, ctypes.byref(r))
    pt = POINTL((r.left + r.right) // 2, r.top + (r.bottom - r.top) * 2 // 3)
    effect = W.DWORD(1)        # copy
    hr1 = method(target, 3, ctypes.c_long, ctypes.c_void_p, W.DWORD, POINTL, ctypes.POINTER(W.DWORD))(target, data, 1, pt, ctypes.byref(effect))
    e1 = effect.value
    effect = W.DWORD(1)
    hr2 = method(target, 4, ctypes.c_long, W.DWORD, POINTL, ctypes.POINTER(W.DWORD))(target, 1, pt, ctypes.byref(effect))
    e2 = effect.value
    effect = W.DWORD(1)
    hr3 = method(target, 6, ctypes.c_long, ctypes.c_void_p, W.DWORD, POINTL, ctypes.POINTER(W.DWORD))(target, data, 0, pt, ctypes.byref(effect))
    log.append('enter hr=%x effect=%d | over hr=%x effect=%d | drop hr=%x effect=%d at %d,%d' % (hr1 & 0xffffffff, e1, hr2 & 0xffffffff, e2, hr3 & 0xffffffff, effect.value, pt.x, pt.y))
    method(data, 2, ctypes.c_ulong)(data)
    method(item, 2, ctypes.c_ulong)(item)
    return hr3 == 0


def load(nki, name, settle=14.0, park=True, verbose=True, picture=None):
    """Returns the saved state path, or None."""
    if not os.path.isfile(nki):
        raise SystemExit('no such instrument file: ' + nki)
    say = (lambda *a: print(*a, flush=True)) if verbose else (lambda *a: None)
    plugin = load_plugin(KONTAKT)
    empty = len(plugin.raw_state)
    main_tid = kernel32.GetCurrentThreadId()
    close = threading.Event()
    log, state = [], {'target': None, 'done': False, 'hook': None}

    def hook(code, wparam, lparam):
        try:
            if code >= 0 and not state['done']:
                msg = ctypes.cast(lparam, ctypes.POINTER(W.MSG)).contents
                if msg.message == TRIGGER:
                    state['done'] = True
                    state['ok'] = drop_file(state['target'], nki, log)
        except Exception as e:            # never let an error escape into Kontakt's message loop
            log.append('hook error %r' % (e,))
        return user32.CallNextHookEx(None, code, wparam, lparam)
    hook_c = HOOKPROC(hook)

    def driver():
        try:
            t0 = time.time()
            target = None
            while time.time() - t0 < 150 and not target:
                time.sleep(0.5)
                tops, allw = windows_of_this_process()
                if park:
                    for t in tops:
                        user32.SetWindowPos(t, None, -6000, 60, 0, 0, 0x0001 | 0x0004 | 0x0010)   # no resize, keep order, do not activate
                cands = [h for h in allw if h not in tops and user32.GetPropW(h, 'OleDropTargetInterface') and describe(h).startswith('Qt')]   # Kontakt's own panel (it is built with Qt), not the frame round it
                if not cands and time.time() - t0 > 100:
                    cands = [h for h in allw if user32.GetPropW(h, 'OleDropTargetInterface')]
                if verbose and int(time.time() - t0) % 20 == 0 and time.time() - t0 - int(time.time() - t0) < 0.5:
                    say('  %3.0f s: %d windows: %s' % (time.time() - t0, len(allw), ' || '.join(describe(h) for h in allw[:8])))
                if cands:
                    # the biggest window that takes drops is Kontakt's main panel
                    def area(h):
                        r = W.RECT()
                        user32.GetWindowRect(h, ctypes.byref(r))
                        return (r.right - r.left) * (r.bottom - r.top)
                    target = max(cands, key=area)
            if not target:
                log.append('no window that accepts drops; windows: ' + ' || '.join(describe(h) for h in windows_of_this_process()[1][:12]))
                return
            say('window ready after %.0f s: %s' % (time.time() - t0, describe(target)))
            time.sleep(4.0)                                   # let the panel finish building itself
            state['target'] = target
            state['hook'] = user32.SetWindowsHookExW(WH_GETMESSAGE, hook_c, None, main_tid)
            for _ in range(40):
                if state['done']:
                    break
                user32.PostThreadMessageW(main_tid, TRIGGER, 0, 0)
                time.sleep(0.25)
            say('drop:', '; '.join(log) or 'not delivered')
            time.sleep(settle)                                # samples load in the background
            if picture:
                try:
                    snap(windows_of_this_process()[0][0], picture)
                except Exception as e:
                    log.append('picture error %r' % (e,))
        except Exception as e:
            log.append('driver error %r' % (e,))
        finally:
            if state['hook']:
                user32.UnhookWindowsHookEx(state['hook'])
            close.set()

    threading.Thread(target=driver, daemon=True).start()
    plugin.show_editor(close)
    if log and verbose:
        say('log:', '; '.join(log))
    raw = plugin.raw_state
    say('state: %d bytes (empty rack was %d)' % (len(raw), empty))
    # does it make sound? a few notes across the keyboard
    msgs = []
    for i, n in enumerate((36, 38, 42, 45, 57, 60, 64) if len(sys.argv) < 4 or not sys.argv[3].isdigit() else [int(x) for x in sys.argv[3:] if x.isdigit()]):
        msgs += [(bytes([0x90, n, 100]), 0.2 + i * 0.3), (bytes([0x80, n, 0]), 0.4 + i * 0.3)]
    os.makedirs(PATCHES, exist_ok=True)
    out = os.path.join(PATCHES, name + '.kstate')
    if len(raw) > empty * 4:                                  # something is in the rack: keep it even if the sound check below fails
        with open(out, 'wb') as f:
            f.write(raw)
    peak = 0.0
    ready(plugin)
    for attempt in range(4):                                  # big kits go on loading their samples for a while
        audio = plugin(msgs, duration=3.0, sample_rate=48000, num_channels=2, buffer_size=512, reset=False)
        peak = float(np.abs(audio).max())
        say('test notes, try %d: peak %.4f' % (attempt + 1, peak))
        if peak >= 1e-4:
            break
        pump(8)
    if peak < 1e-4:
        return None
    with open(out + '.txt', 'w', encoding='utf-8') as f:
        f.write(nki + '\n')
    say('saved', out)
    return out


if __name__ == '__main__':
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    pic = [a[7:] for a in sys.argv if a.startswith('--snap=')]
    wait = [float(a[9:]) for a in sys.argv if a.startswith('--settle=')]
    ok = load(sys.argv[1], sys.argv[2], settle=wait[0] if wait else 14.0, park='--show' not in sys.argv, picture=pic[0] if pic else None)
    sys.exit(0 if ok else 1)
