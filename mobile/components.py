"""Reusable widgets for PocketCloud.

AppBar, BottomNav, ItemCard, PrimaryButton, FormField, StatusProgress,
EmptyState (required by Assignment 2) plus small helpers used by all screens.
"""
from kivy.app import App
from kivy.clock import Clock
from kivy.graphics import Color, Line, Rectangle, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.properties import NumericProperty
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget

import theme
from theme import hex_to_rgba as rgba


# --------------------------------------------------------------------------
# Basic building blocks
# --------------------------------------------------------------------------
class RoundedBox(BoxLayout):
    """A BoxLayout with a rounded background and an optional border."""

    def __init__(self, bg=theme.WHITE, border=None,
                 radius=theme.CORNER_RADIUS_DP, **kwargs):
        super().__init__(**kwargs)
        self._radius = dp(radius)
        with self.canvas.before:
            self._bg_color = Color(*rgba(bg))
            self._bg_rect = RoundedRectangle(
                pos=self.pos, size=self.size, radius=[self._radius])
            self._border_color = Color(*rgba(border or theme.SECONDARY))
            self._border_line = Line(
                rounded_rectangle=(self.x, self.y, self.width, self.height,
                                   self._radius),
                width=dp(1))
        self._border_color.a = 1 if border else 0
        self.bind(pos=self._update_canvas, size=self._update_canvas)

    def _update_canvas(self, *args):
        self._bg_rect.pos = self.pos
        self._bg_rect.size = self.size
        self._border_line.rounded_rectangle = (
            self.x, self.y, self.width, self.height, self._radius)

    def set_bg(self, hex_colour):
        self._bg_color.rgba = rgba(hex_colour)

    def set_border(self, hex_colour):
        if hex_colour:
            self._border_color.rgba = rgba(hex_colour)
        else:
            self._border_color.a = 0


class WrapLabel(Label):
    """Left-aligned label that wraps long text and sizes its own height."""

    def __init__(self, **kwargs):
        kwargs.setdefault("halign", "left")
        kwargs.setdefault("valign", "middle")
        kwargs.setdefault("size_hint_y", None)
        kwargs.setdefault("color", rgba(theme.TEXT))
        kwargs.setdefault("font_size", sp(theme.FONT_BODY_SP))
        super().__init__(**kwargs)
        self.bind(width=self._update_text_width,
                  texture_size=self._update_height)

    def _update_text_width(self, *args):
        self.text_size = (self.width, None)

    def _update_height(self, *args):
        self.height = self.texture_size[1]


def heading(text):
    return WrapLabel(text=text, bold=True,
                     font_size=sp(theme.FONT_HEADER_SP))


def caption(text, halign="left"):
    return WrapLabel(text=text, halign=halign,
                     font_size=sp(theme.FONT_CAPTION_SP),
                     color=rgba(theme.TEXT_MUTED))


def section_title(text):
    return WrapLabel(text=text, bold=True)


def spacer(height_dp=8):
    return Widget(size_hint_y=None, height=dp(height_dp))


# --------------------------------------------------------------------------
# PrimaryButton
# --------------------------------------------------------------------------
class PrimaryButton(ButtonBehavior, RoundedBox):
    """Rounded 48 dp button. variant: 'filled', 'outlined' or 'grey'."""

    STYLES = {
        # variant: (background, border, text colour, pressed background)
        "filled": (theme.PRIMARY, None, theme.WHITE, theme.PRIMARY_DARK),
        "outlined": (theme.WHITE, theme.PRIMARY, theme.PRIMARY, theme.HIGHLIGHT),
        "grey": (theme.SECONDARY, None, theme.TEXT, "#D1D5DB"),
    }

    def __init__(self, text, on_tap=None, variant="filled", **kwargs):
        bg, border, fg, pressed = self.STYLES[variant]
        kwargs.setdefault("size_hint_y", None)
        kwargs.setdefault("height", dp(theme.MIN_TOUCH_DP))
        super().__init__(bg=bg, border=border, **kwargs)
        self._normal_bg = bg
        self._pressed_bg = pressed
        self.label = Label(text=text.upper(), bold=True, font_size=sp(14),
                           color=rgba(fg))
        self.add_widget(self.label)
        self.bind(state=self._on_state)
        if on_tap:
            self.bind(on_release=lambda *args: on_tap())

    def _on_state(self, instance, state):
        self.set_bg(self._pressed_bg if state == "down" else self._normal_bg)


# --------------------------------------------------------------------------
# ItemCard
# --------------------------------------------------------------------------
class ItemCard(ButtonBehavior, RoundedBox):
    """Tappable card: title, optional caption, optional right-side label."""

    def __init__(self, title, caption="", right_text="",
                 right_color=theme.PRIMARY, right_width=64,
                 on_tap=None, highlight=False, min_height=None, **kwargs):
        self._min_height = dp(min_height or theme.MIN_TOUCH_DP)
        self._normal_bg = theme.HIGHLIGHT if highlight else theme.WHITE
        super().__init__(
            orientation="horizontal", bg=self._normal_bg,
            border=theme.SECONDARY, size_hint_y=None,
            height=dp(theme.MIN_TOUCH_DP), padding=dp(12),
            spacing=dp(theme.GAP_DP), **kwargs)
        self._left = BoxLayout(orientation="vertical", size_hint_y=None,
                               spacing=dp(2))
        self._left.bind(minimum_height=self._left.setter("height"))
        self._left.add_widget(WrapLabel(text=title, bold=True))
        if caption:
            self._left.add_widget(WrapLabel(
                text=caption, font_size=sp(theme.FONT_CAPTION_SP),
                color=rgba(theme.TEXT_MUTED)))
        self.add_widget(self._left)
        if right_text:
            right = Label(text=right_text, bold=True, font_size=sp(14),
                          color=rgba(right_color), halign="right",
                          valign="middle", size_hint_x=None,
                          width=dp(right_width))
            right.bind(size=right.setter("text_size"))
            self.add_widget(right)
        self._left.bind(height=self._fit)
        self._fit()
        self.bind(state=self._on_state)
        if on_tap:
            self.bind(on_release=lambda *args: on_tap())

    def _fit(self, *args):
        self.height = max(self._left.height + dp(24), self._min_height)

    def _on_state(self, instance, state):
        self.set_bg("#F1F5F9" if state == "down" else self._normal_bg)


# --------------------------------------------------------------------------
# FormField
# --------------------------------------------------------------------------
class FormField(BoxLayout):
    """Label + text input + error message line."""

    def __init__(self, label, hint="", text="", input_filter=None,
                 on_text=None, **kwargs):
        super().__init__(orientation="vertical", size_hint_y=None,
                         spacing=dp(4), **kwargs)
        self.bind(minimum_height=self.setter("height"))
        self._has_error = False
        self.add_widget(WrapLabel(text=label, bold=True, font_size=sp(14)))

        self._box = RoundedBox(bg=theme.WHITE, border=theme.SECONDARY,
                               size_hint_y=None,
                               height=dp(theme.MIN_TOUCH_DP),
                               padding=[dp(12), 0, dp(12), 0])
        self.input = TextInput(
            text=text, hint_text=hint, multiline=False,
            input_filter=input_filter, background_normal="",
            background_active="", background_color=(0, 0, 0, 0),
            foreground_color=rgba(theme.TEXT),
            hint_text_color=rgba(theme.TEXT_MUTED),
            cursor_color=rgba(theme.PRIMARY), font_size=sp(theme.FONT_BODY_SP))
        self._box.add_widget(self.input)
        self.add_widget(self._box)

        self._error = Label(text="", size_hint_y=None, height=0,
                            font_size=sp(theme.FONT_CAPTION_SP),
                            color=rgba(theme.ERROR), halign="left",
                            valign="middle")
        self._error.bind(size=self._error.setter("text_size"))
        self.add_widget(self._error)

        self._on_text = on_text
        self.input.bind(focus=self._refresh_border, text=self._text_changed,
                        size=self._center_text)
        Clock.schedule_once(self._center_text, 0)

    @property
    def value(self):
        return self.input.text.strip()

    def set_error(self, message):
        self._has_error = bool(message)
        self._error.text = message or ""
        self._error.height = dp(20) if message else 0
        self._refresh_border()

    def _text_changed(self, instance, value):
        if self._has_error:
            self.set_error("")
        if self._on_text:
            self._on_text(value)

    def _refresh_border(self, *args):
        if self._has_error:
            self._box.set_border(theme.ERROR)
        elif self.input.focus:
            self._box.set_border(theme.PRIMARY)
        else:
            self._box.set_border(theme.SECONDARY)

    def _center_text(self, *args):
        pad = max(0, (self.input.height - self.input.line_height) / 2)
        self.input.padding = [0, pad, 0, pad]


# --------------------------------------------------------------------------
# StatusProgress
# --------------------------------------------------------------------------
class ProgressBarWidget(Widget):
    value = NumericProperty(0)  # 0 to 100

    def __init__(self, **kwargs):
        super().__init__(size_hint_y=None, height=dp(8), **kwargs)
        with self.canvas:
            Color(*rgba(theme.SECONDARY))
            self._track = RoundedRectangle(radius=[dp(4)])
            Color(*rgba(theme.PRIMARY))
            self._fill = RoundedRectangle(radius=[dp(4)])
        self.bind(pos=self._update, size=self._update, value=self._update)

    def _update(self, *args):
        self._track.pos = self.pos
        self._track.size = self.size
        width = self.width * max(0, min(100, self.value)) / 100
        self._fill.pos = self.pos
        self._fill.size = (width, self.height)


class StatusProgress(RoundedBox):
    """File name, 'NN% - status' text and a progress bar."""

    def __init__(self, name, percent=0, status="Queued", **kwargs):
        super().__init__(orientation="vertical", bg=theme.WHITE,
                         border=theme.SECONDARY, size_hint_y=None,
                         padding=dp(12), spacing=dp(4), **kwargs)
        self.bind(minimum_height=self.setter("height"))
        self._name = WrapLabel(text=name, bold=True)
        self._status = WrapLabel(font_size=sp(theme.FONT_CAPTION_SP),
                                 color=rgba(theme.TEXT_MUTED))
        self._bar = ProgressBarWidget()
        self.add_widget(self._name)
        self.add_widget(self._status)
        self.add_widget(self._bar)
        self.set_progress(percent, status)

    def set_progress(self, percent, status):
        # Percentage AND text, so the state is not shown by colour alone.
        self._status.text = "%d%% \u2022 %s" % (percent, status)
        self._bar.value = percent


# --------------------------------------------------------------------------
# EmptyState
# --------------------------------------------------------------------------
class EmptyState(BoxLayout):
    def __init__(self, title="Nothing here", message="", **kwargs):
        super().__init__(orientation="vertical", size_hint_y=None,
                         height=dp(140), padding=dp(24),
                         spacing=dp(4), **kwargs)
        self.add_widget(WrapLabel(text=title, bold=True, halign="center",
                                  font_size=sp(18)))
        if message:
            self.add_widget(caption(message, halign="center"))


# --------------------------------------------------------------------------
# AppBar
# --------------------------------------------------------------------------
class BackButton(ButtonBehavior, Label):
    pass


class AppBar(BoxLayout):
    def __init__(self, title="", show_back=False, on_back=None, **kwargs):
        super().__init__(orientation="horizontal", size_hint_y=None,
                         height=dp(56), **kwargs)
        with self.canvas.before:
            Color(*rgba(theme.PRIMARY))
            self._rect = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self._update, size=self._update)

        self.back_button = BackButton(
            text="<", bold=True, font_size=sp(24), color=rgba(theme.WHITE),
            size_hint_x=None, width=dp(theme.MIN_TOUCH_DP))
        if on_back:
            self.back_button.bind(on_release=lambda *args: on_back())
        self.add_widget(self.back_button)

        self.title_label = Label(
            text=title, bold=True, font_size=sp(20),
            color=rgba(theme.WHITE), halign="left", valign="middle")
        self.title_label.bind(size=self.title_label.setter("text_size"))
        self.add_widget(self.title_label)
        self.set_back(show_back)

    def _update(self, *args):
        self._rect.pos = self.pos
        self._rect.size = self.size

    def set_title(self, title):
        self.title_label.text = title

    def set_back(self, visible):
        self.back_button.width = dp(theme.MIN_TOUCH_DP) if visible else dp(16)
        self.back_button.opacity = 1 if visible else 0
        self.back_button.disabled = not visible


# --------------------------------------------------------------------------
# BottomNav
# --------------------------------------------------------------------------
class NavTab(ButtonBehavior, Label):
    pass


class BottomNav(BoxLayout):
    TABS = [("home", "Home"), ("files", "Files"),
            ("backup", "Backup"), ("settings", "Settings")]

    def __init__(self, on_select=None, **kwargs):
        super().__init__(orientation="horizontal", size_hint_y=None,
                         height=dp(56), **kwargs)
        with self.canvas.before:
            Color(*rgba(theme.WHITE))
            self._bg = Rectangle(pos=self.pos, size=self.size)
            Color(*rgba(theme.SECONDARY))
            self._line = Rectangle(pos=self.pos, size=(self.width, dp(1)))
        self.bind(pos=self._update, size=self._update)

        self._on_select = on_select
        self._tabs = {}
        for key, text in self.TABS:
            tab = NavTab(text=text, font_size=sp(14))
            tab.bind(on_release=lambda inst, k=key: self._select(k))
            self._tabs[key] = tab
            self.add_widget(tab)
        self.set_active(None)

    def _update(self, *args):
        self._bg.pos = self.pos
        self._bg.size = self.size
        self._line.pos = (self.x, self.top - dp(1))
        self._line.size = (self.width, dp(1))

    def _select(self, key):
        if self._on_select:
            self._on_select(key)

    def set_active(self, key):
        for tab_key, tab in self._tabs.items():
            active = tab_key == key
            tab.bold = active
            tab.color = rgba(theme.PRIMARY if active else theme.TEXT_MUTED)

    def show(self, visible):
        self.height = dp(56) if visible else 0
        self.opacity = 1 if visible else 0
        self.disabled = not visible


# --------------------------------------------------------------------------
# Pop-ups (messages and confirmations)
# --------------------------------------------------------------------------
def _make_popup(title, message, buttons):
    content = BoxLayout(orientation="vertical", padding=dp(16),
                        spacing=dp(12))
    content.add_widget(WrapLabel(text=message, color=(1, 1, 1, 1),
                                 font_size=sp(15)))
    content.add_widget(Widget())  # pushes the buttons to the bottom
    row = BoxLayout(size_hint_y=None, height=dp(theme.MIN_TOUCH_DP),
                    spacing=dp(theme.GAP_DP))
    popup = Popup(title=title, content=content, size_hint=(0.9, None),
                  height=dp(280), auto_dismiss=False,
                  separator_color=rgba(theme.PRIMARY))
    for text, variant, action in buttons:
        def handler(action=action):
            popup.dismiss()
            if action:
                action()
        row.add_widget(PrimaryButton(text, variant=variant, on_tap=handler))
    content.add_widget(row)
    return popup


def show_message(title, message, on_close=None):
    _make_popup(title, message, [("OK", "filled", on_close)]).open()


def confirm(title, message, on_yes, yes_text="Delete"):
    _make_popup(title, message, [("Cancel", "outlined", None),
                                 (yes_text, "filled", on_yes)]).open()


# --------------------------------------------------------------------------
# ScreenBase: AppBar on top + scrollable content below
# --------------------------------------------------------------------------
class ScreenBase(Screen):
    def __init__(self, title, show_back=False, **kwargs):
        super().__init__(**kwargs)
        root = BoxLayout(orientation="vertical")
        self.appbar = AppBar(title=title, show_back=show_back,
                             on_back=self.go_back)
        root.add_widget(self.appbar)
        self.scroll = ScrollView(do_scroll_x=False, bar_width=dp(3))
        self.content = BoxLayout(
            orientation="vertical", size_hint_y=None,
            padding=dp(theme.MARGIN_DP), spacing=dp(theme.GAP_DP))
        self.content.bind(minimum_height=self.content.setter("height"))
        self.scroll.add_widget(self.content)
        root.add_widget(self.scroll)
        self.add_widget(root)

    def go_back(self):
        App.get_running_app().back()

    def on_pre_enter(self, *args):
        self.refresh()

    def refresh(self):
        self.content.clear_widgets()
        self.build_content()

    def build_content(self):
        """Override in each screen."""
