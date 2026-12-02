"""
Modul Efek Suara (Audio Feedback) untuk CyberShield.
Menggunakan modul bawaan Windows (winsound) dengan fallback aman
agar tetap berjalan lancar di macOS/Linux tanpa error.
"""

import threading

try:
    import winsound
    HAS_WINSOUND = True
except ImportError:
    HAS_WINSOUND = False

_is_muted = False


def is_muted() -> bool:
    """Mengembalikan status mute audio saat ini."""
    return _is_muted


def set_muted(muted: bool):
    """Mengatur status mute audio."""
    global _is_muted
    _is_muted = bool(muted)


def toggle_mute() -> bool:
    """Membalik status mute audio dan mengembalikan status terbaru."""
    global _is_muted
    _is_muted = not _is_muted
    return _is_muted


def _safe_beep(freq: int, duration: int):
    """Memutar beep dengan aman tanpa error di perangkat tanpa speaker."""
    if HAS_WINSOUND and not _is_muted:
        try:
            winsound.Beep(freq, duration)
        except Exception:
            pass


def _play_async(func):
    """Menjalankan suara di thread terpisah agar tampilan GUI tidak lag."""
    if _is_muted:
        return
    threading.Thread(target=func, daemon=True).start()


def play_notification():
    """Suara notifikasi chat masuk / pilihan hati-hati."""
    if _is_muted:
        return
    def _beep():
        _safe_beep(880, 110)
        _safe_beep(1175, 160)
    _play_async(_beep)


def play_success():
    """Nada positif saat pemain mengambil keputusan aman."""
    if _is_muted:
        return
    def _beep():
        _safe_beep(523, 100)  # C5
        _safe_beep(659, 100)  # E5
        _safe_beep(784, 180)  # G5
    _play_async(_beep)


def play_trap():
    """Suara peringatan bahaya saat pemain terjebak scam."""
    if _is_muted:
        return
    def _beep():
        _safe_beep(320, 220)
        _safe_beep(220, 350)
    _play_async(_beep)