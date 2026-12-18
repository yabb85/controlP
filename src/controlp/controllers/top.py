from ..models import InputModel, TopModel
from ..pioneer import Pioneer


class TopController:

    def __init__(self, app, top_model: TopModel, input_model: InputModel):
        self.app = app
        self.top_model: TopModel = top_model
        self.input_model: InputModel = input_model
        self.app.net.bind(on_result=self.on_result)

    def set_previous(self, previous):
        self.app.set_previous(previous)

    def back_screen(self):
        self.app.back_screen()

    # ---------- UI thread: requests ----------

    def power(self):
        turn_on = self.top_model.power_status != 'PWR0'
        self.app.net.run(self._switch_power, turn_on, name='power', key='power')

    # ---------- UI thread: results ----------

    def on_result(self, service, name, value):
        if name == 'power':
            self._apply_power(value)

    def _apply_power(self, power_status):
        self.top_model.set_power_status(power_status)
        self.input_model.set_power_status(power_status)
        if power_status == 'PWR2':
            self.app.set_screen('input')

    # ---------- worker thread: network only, no Kivy, no model ----------

    @staticmethod
    def _switch_power(player: Pioneer, turn_on):
        if turn_on:
            player.power_on()
        else:
            player.power_off()
        power_status = player.power_status()
        player._clean_buffer()
        return power_status
