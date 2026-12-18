from kivy.utils import platform

from ..models import HomeModel, InputModel, TopModel
from ..pioneer import Pioneer, scan
from ..views import HomeView

class HomeController:

    def __init__(self, app, home_model: HomeModel, top_model: TopModel, input_model: InputModel):
        self.app = app
        self.home_model: HomeModel = home_model
        self.top_model: TopModel = top_model
        self.input_model: InputModel = input_model
        self.device = None
        # self.view = HomeView(controller=self, model=self.model)
        self.app.net.bind(on_result=self.on_result)
        self.load()

    def back_screen(self):
        return True

    def load(self):
        devices = scan()
        self.home_model.refres_all(devices)

    # ---------- UI thread: requests ----------

    def choose(self, name: str):
        device = self.home_model.devices[name]
        if device:
            is_same = self.device and self.device.friendly_name == device.friendly_name
            if is_same:
                self.app.net.run(self._fetch_status, name='device_status', key='device_status')
            else:
                self.device = device
                self.app.net.open(lambda: Pioneer(device.remote_ip, device.remote_port))
                self.app.net.run(self._fetch_status, name='device_open', key='device_open')

    # ---------- UI thread: results ----------

    def on_result(self, service, name, value):
        if name == 'device_open':
            self._apply_open(value)
        elif name == 'device_status':
            self._apply_status(value)

    def _apply_open(self, status):
        power_status, input_status = status
        self.top_model.load(self.device, power_status)
        self.input_model.load(input_status, power_status)
        self.app.set_screen('input')

    def _apply_status(self, status):
        power_status, input_status = status
        if self.input_model.input_status != input_status:
            self.input_model.set_input_status(input_status)
        if self.top_model.power_status != power_status:
            self.top_model.set_power_status(power_status)
            self.input_model.set_power_status(power_status)
        self.app.set_screen('input')

    # ---------- worker thread: network only, no Kivy, no model ----------

    @staticmethod
    def _fetch_status(player):
        power_status = player.power_status()
        input_status = player.input_status()
        return power_status, input_status
