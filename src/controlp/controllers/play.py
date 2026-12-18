from datetime import timedelta
from time import sleep

from controlp.pioneer import Pioneer
from kivy.clock import Clock

from ..models import BottomModel, PlayModel


class PlayController:
    wait_retries = 20
    refresh_every = 10

    def __init__(self, app, play_model, bottom_model):
        self.app = app
        self.play_model: PlayModel = play_model
        self.bottom_model: BottomModel = bottom_model
        self.event = None
        self.cpt = 0
        self.app.net.bind(on_result=self.on_result)

    # ---------- UI thread: requests ----------

    def refresh_status(self):
        self.app.net.run(self._fetch_status, name='play_status', key='play_status')

    def previous(self):
        self._command('previous')

    def play_pause(self):
        if self.play_model.play in (0, 1):
            self._command('play')
        elif self.play_model.play == 2:
            self._command('pause')

    def next(self):
        self._command('next')

    def shuffle(self):
        self._command('shuffle')

    def repeat(self):
        self._command('repeat')

    def back_screen(self):
        self.app.net.call('ret')
        self.app.back_screen()

    def _command(self, method):
        self.app.net.run(self._fetch_command, method, name='play_status')

    # ---------- UI thread: clock ----------

    def start_clock(self):
        self.stop_clock()
        self.event = Clock.schedule_interval(self.clock_refresh, 1)

    def stop_clock(self):
        if self.event:
            self.event.cancel()
            self.event = None

    def clock_refresh(self, dt):
        diff = timedelta(milliseconds=dt * 1000)
        if self.cpt >= self.refresh_every:
            self.refresh_status()
            self.cpt = 0
        else:
            self.cpt += 1
            if self.play_model.play == 2:
                self.play_model.elapsed_time_s += diff
                if self.play_model.elapsed_time_s < self.play_model.duration_s:
                    minutes = int(self.play_model.elapsed_time_s / timedelta(minutes=1))
                    seconds = self.play_model.elapsed_time_s.seconds % 60
                    self.play_model.elapsed_time = f'{minutes}:{seconds:02}'
                    self.play_model.notify_observers()
                else:
                    self.refresh_status()

    # ---------- UI thread: results ----------

    def on_result(self, service, name ,value):
        if name == 'play_status':
            self._apply_status(value)

    def _apply_status(self, status):
        view_type = status.get('type', None)
        if view_type == '01':
            self.bottom_model.set_play(False)
            self.app.set_screen('explore')
        elif view_type in ('02', '03'):
            self.play_model.load(status)
            self.bottom_model.set_play(True)
        elif view_type and view_type == '06':
            self.bottom_model.set_play(False)

    # ---------- worker thread: network only, no Kivy, no model ----------

    @classmethod
    def _fetch_command(cls, player, method):
        getattr(player, method)()
        return cls._fetch_status(player)

    @classmethod
    def _fetch_status(cls, player:Pioneer):
        status = player.screen_status()
        retries = 0
        while status.get('type') == '06' and retries < cls.wait_retries:
            sleep(0.1)
            status = player.screen_status()
            retries += 1
        if status.get('type') in ('02', '03'):
            status.update(player.img_status())
        return status
