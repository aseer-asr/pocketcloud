from kivy.app import App
from kivy.uix.label import Label


class TestApp(App):
    def build(self):
        return Label(text="PocketCloud - Kivy chal raha hai!", font_size=28)


TestApp().run()