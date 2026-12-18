from controlp.pioneer import Pioneer

from ..models import InputModel

class InputController:

    def __init__(self, app, input_model: InputModel):
        self.app = app
        self.input_model: InputModel = input_model
        self.app.net.bind(on_result=self.on_result)

    # ---------- UI thread: requests ----------

    def choose_input(self, code: int):
        print('choose_input')
        if self.input_model.power_status == 'PWR0':
            if code != self.input_model.input_status:
                self.app.net.run(self._select_input, code, name='input', key='input')
            else:
                self.app.set_screen('explore')

    # ---------- UI thread: results ----------

    def on_result(self, service, name , value):
        if name == 'input':
            self._apply_input(value)

    def _apply_input(self, input_status):
        print('_apply_input')
        self.input_model.set_input_status(input_status)
        self.app.set_screen('explore')

    # ---------- worker thread: network only, no Kivy, no model ----------

    @staticmethod
    def _select_input(player: Pioneer, input_status):
        print('_select_input')
        player.set_input(input_status)
        return input_status
