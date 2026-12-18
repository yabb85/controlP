

class AmplifierController:

    def __init__(self, app, amplifier_model):
        self.app = app
        self.amplifier_model = amplifier_model
        # self.app.net.bind(on_result=self.on_result)

    def back_screen(self):
        self.app.back_screen()

    def load(self):
        self.amplifier_model.set_active(self.app.config.getboolean('pioneer', 'amplifier'))

    def set_active(self, active: bool):
        if self.amplifier_model.get_active() != active:
            self.app.config.set('pioneer', 'amplifier', active)
            self.app.config.write()
            self.amplifier_model.set_active(active)

    def open_window(self):
        self.app.set_previous(self.app.sm.current)
        self.app.set_screen('other_devices')

    # ---------- UI thread: requests ----------

    def start_stop_amplifier(self):
        # self.app.network_player.ampli_power()
        self.app.net.call('ampli_power', name='ampli_power', key='ampli_power')

    def change_input(self):
        # self.app.network_player.next_source()
        self.app.net.call('next_source', name='next_source', key='next_source')

    def vol_down(self):
        # self.app.network_player.volume_down()
        self.app.net.call('volume_down', name='volume', key='volume')

    def vol_up(self):
        # self.app.network_player.volume_up()
        self.app.net.call('volume_up', name='volume', key='volume')

    # ---------- UI thread: results ----------

    # def on_result(self, service, name, value):
        # if name == 'ampli_power':
            # self._apply_ampli_power(value)

    # def _apply_ampli_power(self, power_status):
        # pass

    # def _apply_ampli_input(self, input_status):
        # pass

