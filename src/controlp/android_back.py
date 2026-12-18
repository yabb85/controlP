from kivy.clock import Clock
from kivy.utils import platform

_callback = None  # keep a strong reference: otherwise Java side loses it (GC)


def install_back_handler(on_back) -> bool:
    """Android 13+: intercept the back gesture/button. Returns True if installed."""
    installed = False
    if platform == 'android':
        from jnius import PythonJavaClass, autoclass, java_method
        from android.runnable import run_on_ui_thread

        build_version = autoclass('android.os.Build$VERSION')
        if build_version.SDK_INT >= 33:

            class BackCallback(PythonJavaClass):
                __javainterfaces__ = ['android/window/OnBackInvokedCallback']
                __javacontext__ = 'app'

                @java_method('()V')
                def onBackInvoked(self):
                    # Android UI thread -> Kivy main thread
                    Clock.schedule_once(lambda dt: on_back(), 0)

            @run_on_ui_thread
            def register():
                global _callback
                activity = autoclass('org.kivy.android.PythonActivity').mActivity
                _callback = BackCallback()
                activity.getOnBackInvokedDispatcher().registerOnBackInvokedCallback(0, _callback)

            register()
            installed = True
    return installed
