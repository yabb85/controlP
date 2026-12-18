from ..models import BottomModel

class BottomController:

    def __init__(self, app, bottom_model, explore_controller):
        self.app = app
        self.bottom_model: BottomModel = bottom_model
        self.explore_controller = explore_controller
        self.app.net.bind(on_result=self.on_result)

    def set_screen(self, screen_name=None):
        if not screen_name:
            screen_name = self.app.sm.current
        self.bottom_model.set_screen(screen_name)

    def refresh_view(self):
        if self.bottom_model.get_screen() == 'explore':
            self.explore_controller.refresh_menu()

    # ---------- UI thread: requests ----------

    def current_play(self):
        self.app.net.call('current_play', name='current_play', key='current_play')

    # ---------- UI thread: results ----------

    def on_result(self, service, name, value):
        if name == 'current_play':
            self.app.set_screen('play')
