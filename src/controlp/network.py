from queue import Queue
from threading import RLock, Thread

from kivy.clock import Clock
from kivy.event import EventDispatcher
from kivy.properties import BooleanProperty, StringProperty


class NetworkService(EventDispatcher):

    __events__ = ('on_result', 'on_error')

    connected = BooleanProperty
    error = StringProperty

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._queue = Queue()
        self._pending = set()
        self._player = None
        self._lock = RLock()
        self._connected = False
        self._thread = Thread(target=self._run, name='network-service', daemon=True)
        self._thread.start()

    # ---------- default event handlers ----------

    def on_result(self, name, value):
        pass

    def on_error(self, name, err):
        pass

    # ---------- public API (UI thread) ----------

    def open(self, factory) -> bool:
        return self._post('open', factory, key='open')

    def close(self) -> bool:
        return self._post('close', key='close')

    def reconnect(self) -> bool:
        return self._post('reconnect', key='reconnect')

    def call(self, method, *args, name=None, key=None) -> bool:
        return self._post('run', _method_caller(method), args, name, key=key)

    def run(self, fn, *args, name=None, key=None) -> bool:
        """Queue fn(player, *args); result dispatched as on_result(name, value) if name is set."""
        return self._post('run', fn, args, name, key=key)

    def stop(self):
        self._queue.put(None)

    # ---------- internals ----------

    def _post(self, cmd, *args, key=None) -> bool:
        accepted = True
        with self._lock:
            if key and key in self._pending:
                accepted = False
            elif key:
                self._pending.add(key)
        if accepted:
            self._queue.put((cmd, args, key))
        return accepted

    def _publish(self, **values) -> None:
        def apply(dt):
            for prop, value in values.items():
                setattr(self, prop, value)
        Clock.schedule_once(apply, 0)

    def _dispatch(self, event, *args) -> None:
        Clock.schedule_once(lambda dt: self.dispatch(event, *args), 0)

    def _run(self):
        running = True
        while running:
            task = self._queue.get()
            if not task:
                self._do_close()
                running = False
            else:
                cmd, args, key = task
                with self._lock:
                    self._pending.discard(key)
                try:
                    getattr(self, '_do_' + cmd)(*args)
                except Exception as e:  # noqa: BLE001
                    print('network service error', cmd, repr(e))
                    self._connected = False
                    self._publish(connected=False, error=f'{cmd}: {e}')
                    self._dispatch('on_error', key or cmd, e)

    def _do_open(self, factory):
        self._do_close()
        self._player = factory()
        self._do_reconnect()

    def _do_close(self):
        self._connected = False
        if self._player:
            try:
                self._player.close()
            except Exception as err:
                print(f'close error: {err}')
        self._publish(connected=False)

    def _do_reconnect(self):
        self._connected = self._player.socket is not None
        if self._player and not self._connected:
            self._player.connect()
            self._connected = True
        self._publish(connected=self._connected, error='')

    def _do_run(self, fn, args, name):
        if not self._player or not self._connected:
            err = RuntimeError('not connected')
            self._publish(error=f'{name}: not connected')
            self.dispatch('on_error', name, err)
        else:
            value = fn(self._player, *args)
            if name:
                self._dispatch('on_result', name, value)


def _method_caller(method):
    def caller(player, *args):
        return getattr(player, method)(*args)
    return caller
