#!/usr/bin/python3
"""Native Linux companion for Lab Desk Camera."""
import json
import os
from pathlib import Path
from queue import Empty
import sys

import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Gdk", "4.0")
from gi.repository import Gdk, Gio, GLib, Gtk
from camera import Camera, Look, MODES

APP_ID = "io.github.rustyameadows.LabDeskCamera"
HERE = Path(__file__).resolve().parent
CONFIG = Path(GLib.get_user_config_dir()) / "lab-desk-camera" / "settings.json"


def text(value, css=None):
    widget = Gtk.Label(label=value, xalign=0)
    if css:
        widget.add_css_class(css)
    return widget


def box(vertical=False, spacing=0, css=None):
    widget = Gtk.Box(orientation=Gtk.Orientation.VERTICAL if vertical else Gtk.Orientation.HORIZONTAL,
                     spacing=spacing)
    if css:
        widget.add_css_class(css)
    return widget


def icon_button(name, tip, action):
    button = Gtk.Button(icon_name=name, tooltip_text=tip)
    button.set_accessible_role(Gtk.AccessibleRole.BUTTON)
    button.connect("clicked", action)
    return button


def expanding(widget):
    widget.set_hexpand(True)
    return widget


def prefs():
    try:
        values = json.loads(CONFIG.read_text())
        return values if isinstance(values, dict) else {}
    except (OSError, ValueError):
        return {}


def integer(values, key, default, low, high):
    n = values.get(key)
    return n if type(n) is int and low <= n <= high else default


class Window(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="Lab Desk Camera")
        self.set_default_size(1112, 720)
        self.set_size_request(730, 470)
        self.set_icon_name(APP_ID)
        self.values = prefs()
        self.mode = integer(self.values, "preview", 0, 0, 3)
        self.still_choice = integer(self.values, "still", 0, 0, 1)
        self.rotation = integer(self.values, "quarter_turns", 0, 0, 3) * 90
        self.brightness = integer(self.values, "brightness", 100, 50, 150)
        self.contrast = integer(self.values, "contrast", 100, 50, 150)
        pictures = GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_PICTURES) or Path.home() / "Pictures"
        self.folder = Path(pictures) / "Lab Desk Camera"
        stored = self.values.get("folder")
        if isinstance(stored, str) and Path(stored).is_absolute():
            self.folder = Path(stored)
        self.mirrored = self.values.get("mirror") is True
        self.last_path = None
        self.pending = False
        self.connected = False
        self.camera = Camera(self.mode, self.look())
        self.settings_timer = 0
        self.closing = False

        header = Gtk.HeaderBar()
        header.set_show_title_buttons(True)
        header.add_css_class("topbar")
        header.set_title_widget(Gtk.Box())
        brand = box(spacing=12)
        brand.set_valign(Gtk.Align.CENTER)
        mark = Gtk.Image.new_from_file(str(HERE / "lab-desk-camera.png"))
        mark.set_pixel_size(34)
        brand.append(mark)
        brand.append(text("Lab Desk Camera", "brand"))
        header.pack_start(brand)
        self.indicator = text("Connecting", "indicator")
        header.pack_end(self.indicator)
        self.set_titlebar(header)

        content = box(vertical=True)
        self.set_child(content)
        work = box(spacing=16, css="workspace")
        work.set_vexpand(True)
        content.append(work)

        viewer = box(vertical=True, css="viewer")
        work.append(expanding(viewer))
        self.stage = Gtk.Stack()
        self.stage.add_css_class("stage")
        self.stage.set_vexpand(True)
        self.stage.set_hhomogeneous(False)
        self.stage.set_vhomogeneous(False)
        viewer.append(self.stage)
        self.picture = Gtk.Picture()
        self.picture.set_can_shrink(True)
        self.picture.set_content_fit(Gtk.ContentFit.CONTAIN)
        self.picture.set_alternative_text("Live camera preview")
        self.stage.add_named(self.picture, "live")
        waiting = box(vertical=True, spacing=12)
        waiting.set_halign(Gtk.Align.CENTER)
        waiting.set_valign(Gtk.Align.CENTER)
        glyph = Gtk.Image.new_from_icon_name("camera-web-symbolic")
        glyph.set_pixel_size(36)
        glyph.add_css_class("muted")
        waiting.append(glyph)
        self.wait_title = text("Opening camera", "section")
        self.wait_title.set_halign(Gtk.Align.CENTER)
        waiting.append(self.wait_title)
        self.wait_detail = text("", "muted")
        self.wait_detail.set_wrap(True)
        self.wait_detail.set_max_width_chars(40)
        self.wait_detail.set_justify(Gtk.Justification.CENTER)
        waiting.append(self.wait_detail)
        self.retry = Gtk.Button(label="Retry")
        self.retry.set_halign(Gtk.Align.CENTER)
        self.retry.set_visible(False)
        self.retry.connect("clicked", lambda *_: self.camera.commands.put(("retry", None)))
        waiting.append(self.retry)
        self.stage.add_named(waiting, "waiting")
        self.stage.set_visible_child_name("waiting")
        strip = box(spacing=8, css="strip")
        viewer.append(strip)
        strip.append(expanding(text("Live preview", "strip-title")))
        self.readout = text("—", "mono")
        strip.append(self.readout)

        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroll.set_size_request(284, -1)
        scroll.add_css_class("panel")
        work.append(scroll)
        panel = box(vertical=True, spacing=12, css="panel-inner")
        scroll.set_child(panel)

        panel.append(text("Capture", "section"))
        self.preview_select = self.dropdown(panel, "Preview mode",
            [f"{w} × {h}   ·   {fps} fps" for w,h,fps in MODES], self.mode)
        self.preview_select.connect("notify::selected", self.change_preview)
        self.still_select = self.dropdown(panel, "Photo size",
            ["Full sensor  ·  5 MP", "Match preview"], self.still_choice)
        self.still_select.connect("notify::selected", self.change_still)
        self.shutter = Gtk.Button()
        shutter_inner = box(spacing=9)
        shutter_inner.set_halign(Gtk.Align.CENTER)
        shutter_inner.append(Gtk.Image.new_from_icon_name("edit-copy-symbolic"))
        self.shutter_text = text("Copy to clipboard")
        shutter_inner.append(self.shutter_text)
        self.shutter.set_child(shutter_inner)
        self.shutter.add_css_class("shutter")
        self.shutter.set_tooltip_text("Capture an image to paste (Ctrl+Enter)")
        self.shutter.set_action_name("win.capture")
        panel.append(self.shutter)
        self.save_button = Gtk.Button(label="Save photo")
        self.save_button.set_tooltip_text("Capture a JPEG to your save folder (Ctrl+S)")
        self.save_button.set_action_name("win.save")
        panel.append(self.save_button)
        panel.append(Gtk.Separator())

        row = box(spacing=8)
        row.append(expanding(text("Image", "section")))
        reset = icon_button("view-refresh-symbolic", "Reset image adjustments", self.reset_look)
        reset.add_css_class("flat")
        row.append(reset)
        panel.append(row)
        self.bright_scale, self.bright_label = self.slider(panel, "Brightness", self.brightness, "brightness")
        self.contrast_scale, self.contrast_label = self.slider(panel, "Contrast", self.contrast, "contrast")
        rotate = box(spacing=6)
        self.rotation_label = text("Rotation", "control-label")
        rotate.append(expanding(self.rotation_label))
        rotate.append(icon_button("object-rotate-left-symbolic", "Rotate 90° left", lambda *_: self.rotate(-90)))
        rotate.append(icon_button("object-rotate-right-symbolic", "Rotate 90° right", lambda *_: self.rotate(90)))
        panel.append(rotate)
        mirror_row = box(spacing=8)
        mirror_row.append(expanding(text("Mirror horizontally", "control-label")))
        self.mirror = Gtk.Switch(active=self.mirrored, valign=Gtk.Align.CENTER)
        self.mirror.set_tooltip_text("Mirror the preview and captured photos")
        self.mirror.connect("notify::active", self.flip)
        mirror_row.append(self.mirror)
        panel.append(mirror_row)
        self.update_rotation_label()

        footer = box(spacing=12, css="footer")
        content.append(footer)
        self.thumb = Gtk.Image.new_from_icon_name("folder-pictures-symbolic")
        self.thumb.set_pixel_size(32)
        self.thumb.add_css_class("thumb")
        footer.append(self.thumb)
        output = box(vertical=True, spacing=2)
        output.set_valign(Gtk.Align.CENTER)
        footer.append(expanding(output))
        self.message = text("Save location", "foot-title")
        self.message.set_ellipsize(3)
        output.append(self.message)
        self.destination = text(str(self.folder), "path")
        self.destination.set_ellipsize(2)
        output.append(self.destination)
        self.open_photo = Gtk.Button(label="Open saved photo")
        self.open_photo.set_visible(False)
        self.open_photo.connect("clicked", lambda *_: self.launch(self.last_path))
        footer.append(self.open_photo)
        folder = Gtk.Button(label="Change folder…")
        folder.connect("clicked", self.change_folder)
        footer.append(folder)

        for name, shortcut in (("capture", "<Control>Return"), ("save", "<Control>s")):
            action = Gio.SimpleAction.new(name, None)
            action.connect("activate", self.capture)
            action.set_enabled(False)
            self.add_action(action)
            app.set_accels_for_action("win." + name, [shortcut])
        self.tick_id = GLib.timeout_add(40, self.tick)
        self.connect("close-request", self.close_camera)

    def dropdown(self, parent, label, options, selected):
        field = box(vertical=True, spacing=5)
        field.append(text(label, "control-label"))
        widget = Gtk.DropDown.new_from_strings(options)
        widget.set_selected(selected)
        widget.set_tooltip_text(label)
        field.append(widget)
        parent.append(field)
        return widget

    def slider(self, parent, title, initial, prop):
        field = box(vertical=True, spacing=2)
        top = box(spacing=8)
        top.append(expanding(text(title, "control-label")))
        value = text(f"{initial}%", "mono")
        top.append(value)
        field.append(top)
        scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 50, 150, 1)
        scale.set_draw_value(False)
        scale.set_value(initial)
        scale.set_tooltip_text(title)
        def changed(widget):
            v = round(widget.get_value())
            setattr(self, prop, v)
            value.set_text(f"{v}%")
            self.change_look()
        scale.connect("value-changed", changed)
        field.append(scale)
        parent.append(field)
        return scale, value

    def look(self):
        return Look(self.rotation, self.mirrored, self.brightness, self.contrast)

    def change_look(self):
        self.camera.commands.put(("look", self.look()))
        self.store_later()

    def rotate(self, angle):
        self.rotation = (self.rotation + angle) % 360
        self.update_rotation_label()
        self.change_look()

    def update_rotation_label(self):
        self.rotation_label.set_text(f"Rotation   {self.rotation}°")

    def flip(self, switch, *_):
        self.mirrored = switch.get_active()
        self.change_look()

    def reset_look(self, *_):
        self.rotation = 0
        self.mirror.set_active(False)
        self.bright_scale.set_value(100)
        self.contrast_scale.set_value(100)
        self.update_rotation_label()
        self.change_look()

    def change_preview(self, widget, *_):
        self.mode = widget.get_selected()
        self.camera.commands.put(("preview", self.mode))
        self.store_later()

    def change_still(self, widget, *_):
        self.still_choice = widget.get_selected()
        self.store_later()

    def capture(self, action, _parameter):
        if self.connected and not self.pending:
            self.pending = True
            self.lookup_action("capture").set_enabled(False)
            self.lookup_action("save").set_enabled(False)
            saving = action.get_name() == "save"
            if saving:
                self.save_button.set_label("Saving…")
            else:
                self.shutter_text.set_text("Copying…")
            folder = self.folder if saving else None
            self.camera.commands.put(("capture", (self.mode if self.still_choice else 3, folder, self.look())))

    def change_folder(self, *_):
        dialog = Gtk.FileDialog(title="Choose where to save photos")
        if self.folder.exists():
            dialog.set_initial_folder(Gio.File.new_for_path(str(self.folder)))
        def selected(dialog, result):
            try:
                path = dialog.select_folder_finish(result).get_path()
                if path:
                    self.folder = Path(path)
                    self.destination.set_text(str(self.folder))
                    self.store_later()
            except GLib.Error as error:
                if not error.matches(Gtk.dialog_error_quark(), Gtk.DialogError.DISMISSED):
                    self.message.set_text(error.message)
        dialog.select_folder(self, None, selected)

    def launch(self, path):
        if path:
            try:
                Gio.AppInfo.launch_default_for_uri(path.as_uri(), None)
            except GLib.Error as error:
                self.message.set_text(error.message)

    def tick(self):
        try:
            while True:
                kind, val = self.camera.events.get_nowait()
                if kind == "status":
                    label, detail = val
                    self.connected = label == "Live"
                    self.indicator.set_text(label)
                    self.indicator.remove_css_class("connected")
                    if self.connected:
                        self.indicator.add_css_class("connected")
                    self.retry.set_visible(label == "Unavailable")
                    if label in ("Disconnected", "Unavailable", "Recovering", "Connecting"):
                        if label != "Connecting" or self.picture.get_paintable() is None:
                            self.picture.set_paintable(None)
                            self.stage.set_visible_child_name("waiting")
                            self.wait_title.set_text({"Disconnected":"Camera disconnected",
                                "Unavailable":"Camera unavailable","Recovering":"Waiting to reconnect",
                                "Connecting":"Opening camera"}[label])
                            self.wait_detail.set_text(detail)
                            self.readout.set_text("—")
                elif kind in ("clipboard", "saved", "error"):
                    self.pending = False
                    self.shutter_text.set_text("Copy to clipboard")
                    self.save_button.set_label("Save photo")
                    if kind == "saved":
                        self.last_path = val
                        self.message.set_text(val.name)
                        self.message.set_tooltip_text(str(val))
                        self.thumb.set_from_file(str(val))
                        self.open_photo.set_visible(True)
                    elif kind == "clipboard":
                        provider = Gdk.ContentProvider.new_for_bytes("image/png", GLib.Bytes.new(val))
                        if self.get_clipboard().set_content(provider):
                            self.message.set_text("Copied to clipboard")
                            self.message.set_tooltip_text("Paste the image with Ctrl+V")
                            self.thumb.set_from_icon_name("edit-copy-symbolic")
                        else:
                            self.message.set_text("Could not copy to the clipboard")
                            self.message.set_tooltip_text(None)
                    else:
                        self.message.set_text(val)
                        self.message.set_tooltip_text(val)
        except Empty:
            pass
        for name in ("capture", "save"):
            self.lookup_action(name).set_enabled(self.connected and not self.pending)
        if self.camera.preview:
            (w, h), rgb, mode = self.camera.preview.pop()
            if self.connected or self.pending:
                texture = Gdk.MemoryTexture.new(w, h, Gdk.MemoryFormat.R8G8B8, GLib.Bytes.new(rgb), w*3)
                self.picture.set_paintable(texture)
                self.stage.set_visible_child_name("live")
                sw, sh, fps = MODES[mode]
                self.readout.set_text(f"{sw} × {sh}   ·   {fps} fps")
        return GLib.SOURCE_CONTINUE

    def store_later(self):
        if self.settings_timer:
            GLib.source_remove(self.settings_timer)
        self.settings_timer = GLib.timeout_add(450, self.store)

    def store(self):
        self.settings_timer = 0
        settings = dict(preview=self.mode, still=self.still_choice, quarter_turns=self.rotation//90,
                        mirror=self.mirrored, brightness=self.brightness, contrast=self.contrast,
                        folder=str(self.folder))
        temp = CONFIG.with_suffix(".tmp")
        try:
            CONFIG.parent.mkdir(parents=True, exist_ok=True)
            temp.write_text(json.dumps(settings) + "\n")
            os.replace(temp, CONFIG)
        except OSError as error:
            self.message.set_text(f"Could not save settings: {error}")
        return GLib.SOURCE_REMOVE

    def close_camera(self, *_):
        if not self.closing:
            self.closing = True
            if self.settings_timer:
                GLib.source_remove(self.settings_timer)
                self.store()
            GLib.source_remove(self.tick_id)
            self.camera.close()
        return False


class Application(Gtk.Application):
    def __init__(self):
        super().__init__(application_id=APP_ID, flags=Gio.ApplicationFlags.DEFAULT_FLAGS)

    def do_activate(self):
        window = self.get_active_window()
        if window is None:
            style = Gtk.CssProvider()
            style.load_from_path(str(HERE / "style.css"))
            Gtk.StyleContext.add_provider_for_display(Gdk.Display.get_default(), style,
                                                     Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
            settings = Gtk.Settings.get_default()
            if settings.find_property("gtk-interface-color-scheme") and hasattr(Gtk, "InterfaceColorScheme"):
                settings.set_property("gtk-interface-color-scheme", Gtk.InterfaceColorScheme.DARK)
            else:
                settings.set_property("gtk-application-prefer-dark-theme", True)
            window = Window(self)
        window.present()


if __name__ == "__main__":
    GLib.set_application_name("Lab Desk Camera")
    GLib.set_prgname("lab-desk-camera")
    sys.exit(Application().run(sys.argv))
