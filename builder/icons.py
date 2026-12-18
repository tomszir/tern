"""The Tern icon set. Everything is drawn from Lucide outlines as templates, so `tern theme` can colour it.

Colours are template placeholders such as {{fg}} or {{sea~bg@0.42}} (see ternlib.render). The tables
map Lucide glyph names to the freedesktop icon names they stand for; a name string holds several
icon names separated by spaces.
"""

import json
import re
import sys

# Symbolic icons: toolbars, menus, dialogs. Lucide glyph -> icon names, turned into icon name -> glyph.
SYMBOLS = {
    name: glyph
    for glyph, names in {
        "plus": "list-add value-increase address-book-new contact-new",
        "minus": "list-remove value-decrease",
        "list-x": "list-remove-all edit-clear-all",
        "x": "window-close edit-clear-x process-stop-x",
        "circle-x": "dialog-error process-stop network-error computer-fail",
        "delete": "edit-clear",
        "copy": "edit-copy",
        "scissors": "edit-cut",
        "clipboard-paste": "edit-paste",
        "trash-2": "edit-delete user-trash",
        "trash": "user-trash-full",
        "search": "edit-find system-search preferences-system-search folder-saved-search",
        "replace": "edit-find-replace",
        "undo-2": "edit-undo document-revert",
        "redo-2": "edit-redo",
        "text-select": "edit-select-all edit-select",
        "pencil": "document-edit text-editor accessories-text-editor",
        "check": "object-select emblem-ok emblem-default edit-done",
        "file-plus": "document-new",
        "folder-open": "document-open folder-open folder-visiting folder-drag-accept",
        "history": "document-open-recent preferences-system-time",
        "save": "document-save media-floppy",
        "save-all": "document-save-as",
        "send": "document-send mail-send send-to",
        "printer": "document-print printer printer-network",
        "file-search": "document-print-preview",
        "settings-2": "document-properties preferences-other document-page-setup",
        "log-out": "application-exit system-log-out",
        "arrow-left": "go-previous",
        "arrow-right": "go-next go-jump",
        "arrow-up": "go-up",
        "arrow-down": "go-down",
        "arrow-up-to-line": "go-top",
        "arrow-down-to-line": "go-bottom network-receive folder-download emblem-downloads",
        "arrow-left-to-line": "go-first",
        "arrow-right-to-line": "go-last",
        "arrow-up-from-line": "network-transmit",
        "arrow-up-down": "network-transmit-receive",
        "house": "go-home user-home",
        "chevron-down": "pan-down",
        "chevron-up": "pan-up",
        "chevron-left": "pan-start",
        "chevron-right": "pan-end",
        "bookmark-plus": "bookmark-new",
        "bookmark": "user-bookmarks emblem-favorite-mark",
        "folder-plus": "folder-new",
        "folder": "folder inode-directory system-file-manager",
        "file-text": "folder-documents x-office-document text-x-generic",
        "music": "folder-music audio-x-generic emblem-music",
        "image": "folder-pictures image-x-generic insert-image image-loading emblem-photos",
        "image-off": "image-missing",
        "film": "folder-videos video-x-generic",
        "layout-template": "folder-templates",
        "users": "folder-publicshare system-users emblem-shared",
        "globe": "folder-remote web-browser network-workgroup preferences-system-network",
        "server": "network-server",
        "monitor": "user-desktop computer video-display preferences-desktop-display video-single-display "
        "emblem-desktop",
        "app-window": "window-new application-x-executable",
        "minimize-2": "view-restore window-restore",
        "maximize-2": "view-fullscreen",
        "maximize": "window-maximize zoom-fit-best",
        "refresh-cw": "view-refresh system-reboot emblem-synchronizing software-update-available",
        "layout-grid": "view-grid view-app-grid",
        "list": "view-list view-list-bullet",
        "columns-3": "view-compact view-continuous",
        "columns-2": "view-dual view-paged",
        "list-ordered": "view-list-ordered",
        "arrow-up-narrow-wide": "view-sort-ascending",
        "arrow-down-wide-narrow": "view-sort-descending",
        "ellipsis-vertical": "view-more",
        "ellipsis": "view-more-horizontal content-loading",
        "menu": "open-menu",
        "pin": "view-pin",
        "eye": "view-reveal",
        "eye-off": "view-conceal",
        "panel-left": "sidebar-show",
        "panel-right": "sidebar-show-right",
        "zoom-in": "zoom-in",
        "zoom-out": "zoom-out",
        "scan": "zoom-original zoom-reset",
        "play": "media-playback-start",
        "pause": "media-playback-pause",
        "square": "media-playback-stop checkbox",
        "circle": "media-record radio",
        "skip-back": "media-skip-backward",
        "skip-forward": "media-skip-forward",
        "rewind": "media-seek-backward",
        "fast-forward": "media-seek-forward",
        "arrow-up-from-dot": "media-eject-dot",
        "repeat": "media-playlist-repeat",
        "repeat-1": "media-playlist-repeat-song",
        "shuffle": "media-playlist-shuffle",
        "captions": "media-view-subtitles",
        "rotate-ccw": "object-rotate-left",
        "rotate-cw": "object-rotate-right",
        "flip-horizontal-2": "object-flip-horizontal",
        "flip-vertical-2": "object-flip-vertical",
        "square-check": "checkbox-checked",
        "square-minus": "checkbox-mixed",
        "circle-dot": "radio-checked",
        "grip-vertical": "list-drag-handle",
        "power": "system-shutdown",
        "lock": "system-lock-screen changes-prevent emblem-readonly channel-secure network-wireless-encrypted",
        "lock-open": "changes-allow channel-insecure",
        "circle-play": "system-run",
        "user": "system-switch-user avatar-default user-info",
        "key-round": "dialog-password",
        "info": "dialog-information help-about preferences-system-details",
        "triangle-alert": "dialog-warning emblem-important software-update-urgent",
        "circle-question-mark": "dialog-question help-browser help-contents help-faq system-help",
        "bold": "format-text-bold",
        "italic": "format-text-italic",
        "underline": "format-text-underline",
        "strikethrough": "format-text-strikethrough",
        "text-align-start": "format-justify-left",
        "text-align-center": "format-justify-center",
        "text-align-end": "format-justify-right",
        "text-align-justify": "format-justify-fill",
        "list-indent-increase": "format-indent-more",
        "list-indent-decrease": "format-indent-less",
        "type": "font-x-generic font-select preferences-desktop-font insert-text",
        "link": "insert-link emblem-symbolic-link inode-symlink",
        "paperclip": "mail-attachment",
        "settings": "preferences-system applications-system preferences-desktop",
        "palette": "preferences-color color-select applications-graphics preferences-desktop-appearance",
        "wallpaper": "preferences-desktop-wallpaper",
        "keyboard": "input-keyboard preferences-desktop-keyboard",
        "mouse": "input-mouse",
        "touchpad": "input-touchpad",
        "gamepad-2": "input-gaming applications-games",
        "pen-tool": "input-tablet",
        "terminal": "utilities-terminal",
        "calculator": "accessories-calculator",
        "wrench": "applications-utilities applications-engineering",
        "package": "package-x-generic system-software-install",
        "puzzle": "application-x-addon",
        "calendar": "x-office-calendar appointment-new",
        "table": "x-office-spreadsheet",
        "presentation": "x-office-presentation",
        "badge-check": "application-certificate",
        "bell": "preferences-system-notifications",
        "bell-off": "notifications-disabled",
        "shield": "security-high security-medium preferences-system-privacy",
        "shield-alert": "security-low",
        "share-2": "preferences-system-sharing",
        "hard-drive": "drive-harddisk drive-harddisk-system drive-harddisk-solidstate drive-multidisk",
        "usb": "drive-removable-media drive-harddisk-usb media-removable drive-removable-media-usb",
        "memory-stick": "media-flash",
        "disc-3": "media-optical drive-optical media-optical-cd media-optical-dvd media-optical-cd-audio",
        "camera": "camera-photo applets-screenshooter",
        "video": "camera-video camera-web",
        "smartphone": "phone",
        "tablet": "tablet computer-apple-ipad pda",
        "headphones": "audio-headphones",
        "headset": "audio-headset",
        "speaker": "audio-speakers",
        "audio-lines": "audio-card",
        "mic": "audio-input-microphone microphone-sensitivity-high microphone-sensitivity-medium "
        "microphone-sensitivity-low",
        "mic-off": "microphone-sensitivity-muted microphone-disabled",
        "volume-2": "audio-volume-high audio-volume-overamplified",
        "volume-1": "audio-volume-medium",
        "volume": "audio-volume-low",
        "volume-x": "audio-volume-muted",
        "sliders-horizontal": "multimedia-volume-control",
        "bluetooth": "bluetooth blueman blueman-tray preferences-system-bluetooth",
        "bluetooth-connected": "bluetooth-active blueman-active blueman-pair",
        "bluetooth-off": "bluetooth-disabled blueman-disabled bluetooth-disconnected",
        "bluetooth-searching": "bluetooth-acquiring",
        "shield-check": "blueman-trust",
        "shield-off": "blueman-untrust",
        "ban": "blueman-block emblem-unreadable action-unavailable",
        "file-up": "blueman-send",
        "ethernet-port": "network-wired",
        "wifi": "network-wireless network-wireless-connected network-wireless-signal-excellent "
        "network-wireless-signal-good",
        "wifi-high": "network-wireless-signal-ok",
        "wifi-low": "network-wireless-signal-weak",
        "wifi-zero": "network-wireless-signal-none",
        "wifi-off": "network-wireless-offline network-offline network-wireless-disabled",
        "router": "modem",
        "plug": "ac-adapter",
        "battery": "battery battery-empty",
        "battery-full": "battery-full battery-level-100",
        "battery-medium": "battery-good battery-level-50",
        "battery-low": "battery-low battery-level-20",
        "battery-warning": "battery-caution",
        "battery-charging": "battery-full-charging battery-good-charging battery-low-charging",
        "sun": "display-brightness weather-clear",
        "moon": "weather-clear-night night-light",
        "cloud": "weather-overcast",
        "star": "starred emblem-favorite star-new",
        "star-off": "non-starred",
        "map-pin": "mark-location find-location",
        "clock": "appointment-soon",
        "alarm-clock": "alarm",
        "mail": "mail-unread mail-message-new",
        "mail-open": "mail-read",
        "reply": "mail-reply-sender",
        "reply-all": "mail-reply-all",
        "forward": "mail-forward",
        "circle-plus": "tab-new",
        "spell-check": "tools-check-spelling",
    }.items()
    for name in names.split()
}

# Programs: coloured tile. Glyph, tile colour, names.
APPS = [
    ("@firefox", "accent", "firefox-esr firefox web-browser internet-web-browser"),
    ("terminal", "fg", "foot utilities-terminal terminal xterm org.gnome.Terminal"),
    ("folder", "sea", "org.xfce.thunar thunar Thunar system-file-manager org.xfce.filemanager"),
    ("pencil-line", "yellow", "org.xfce.mousepad accessories-text-editor text-editor micro org.gnome.TextEditor"),
    ("activity", "green", "btop htop utilities-system-monitor"),
    ("image", "magenta", "multimedia-photo-viewer imv image-viewer eog org.gnome.eog"),
    ("play", "cyan", "mpv multimedia-video-player vlc"),
    ("book-open-text", "warm", "org.pwmt.zathura zathura accessories-document-viewer org.gnome.Evince"),
    ("archive", "yellow", "xarchiver package-manager file-roller org.gnome.FileRoller"),
    ("globe", "blue", "chromium google-chrome internet-explorer epiphany"),
    ("mail", "blue", "thunderbird internet-mail"),
    ("brush", "magenta", "gimp inkscape krita applications-painting"),
    ("file-text", "blue", "libreoffice-writer"),
    ("table", "green", "libreoffice-calc"),
    ("presentation", "warm", "libreoffice-impress"),
    ("files", "fg", "libreoffice-startcenter libreoffice-main"),
    ("music", "cyan", "multimedia-audio-player audacity rhythmbox"),
    ("code-xml", "blue", "code vscode vscodium com.visualstudio.code"),
    ("gamepad-2", "green", "applications-games steam"),
    ("calculator", "fg", "accessories-calculator org.gnome.Calculator"),
]

# Settings and everything else: quiet tile with a light glyph.
QUIET = {
    name: glyph
    for glyph, names in {
        "app-window": "application-default-icon application-x-executable-app",
        "sliders-horizontal": "multimedia-volume-control audio-volume-control pavucontrol",
        "bluetooth": "blueman blueman-device bluetooth preferences-system-bluetooth preferences-bluetooth",
        "sunset": "gammastep redshift",
        "monitor": "network.cycles.wdisplays preferences-desktop-display video-display-settings",
        "settings": "preferences-system preferences-desktop systemsettings",
        "hard-drive": "org.xfce.volman gnome-disks gparted",
        "package": "system-software-install synaptic",
        "refresh-cw": "system-software-update",
        "wallpaper": "preferences-desktop-wallpaper",
        "keyboard": "preferences-desktop-keyboard",
        "shield": "preferences-system-privacy",
        "search": "system-search-app",
        "files": "org.xfce.tumbler",
    }.items()
    for name in names.split()
}

# Places: a folder, with a glyph on it when the name says what is inside.
FOLDERS = {
    "folder": None,
    "inode-directory": None,
    "folder-open": None,
    "folder-drag-accept": None,
    "user-home": "house",
    "go-home": "house",
    "folder-home": "house",
    "folder-documents": "file-text",
    "folder-download": "arrow-down-to-line",
    "folder-music": "music",
    "folder-pictures": "image",
    "folder-videos": "film",
    "folder-templates": "layout-template",
    "folder-publicshare": "users",
    "user-desktop": "monitor",
    "folder-remote": "globe",
    "folder-bookmarks": "bookmark",
    "user-bookmarks": "bookmark",
    "folder-saved-search": "search",
    "network-workgroup": "globe",
    "network-server": "server",
}

# Devices: quiet tile with a glyph in the sea colour.
DEVICES = {
    "computer": "monitor",
    "video-display": "monitor",
    "drive-harddisk": "hard-drive",
    "drive-harddisk-system": "hard-drive",
    "drive-harddisk-solidstate": "hard-drive",
    "drive-harddisk-usb": "usb",
    "drive-multidisk": "hard-drive",
    "drive-removable-media": "usb",
    "drive-removable-media-usb": "usb",
    "media-removable": "usb",
    "media-flash": "memory-stick",
    "drive-optical": "disc-3",
    "media-optical": "disc-3",
    "phone": "smartphone",
    "multimedia-player": "smartphone",
    "tablet": "tablet",
    "computer-apple-ipad": "tablet",
    "camera-photo": "camera",
    "camera-web": "video",
    "printer": "printer",
    "printer-network": "printer",
    "scanner": "scan-line",
    "input-keyboard": "keyboard",
    "input-mouse": "mouse",
    "input-gaming": "gamepad-2",
    "input-tablet": "pen-tool",
    "audio-card": "audio-lines",
    "audio-headphones": "headphones",
    "audio-headset": "headset",
    "audio-speakers": "speaker",
    "audio-input-microphone": "mic",
    "microphone": "mic",
    "network-wired": "ethernet-port",
    "network-wireless": "wifi",
    "modem": "router",
    "battery": "battery",
}

# Files: a sheet with a coloured mark. Glyph (or "=" and letters), mark colour, names.
FILES = [
    ("text-align-start", "dim", "text-x-generic text-plain text-x-preview text-x-log application-x-generic"),
    ("hash", "fg", "text-markdown text-x-markdown text-x-readme"),
    (
        "code",
        "green",
        "text-x-script application-x-shellscript text-x-python text-x-python3 text-x-csrc text-x-chdr "
        "text-x-c++src text-x-java text-rust application-javascript text-javascript application-x-perl "
        "application-x-php text-x-lua text-x-go",
    ),
    (
        "braces",
        "yellow",
        "application-json application-toml application-yaml application-x-yaml text-xml application-xml",
    ),
    ("globe", "accent", "text-html application-xhtml+xml"),
    ("palette", "magenta", "text-css"),
    ("diff", "green", "text-x-patch"),
    ("=PDF", "accent", "application-pdf application-postscript image-vnd.djvu"),
    ("image", "magenta", "image-x-generic image"),
    ("pen-tool", "magenta", "image-svg+xml x-office-drawing"),
    ("music", "cyan", "audio-x-generic audio"),
    ("film", "blue", "video-x-generic video"),
    (
        "archive",
        "yellow",
        "package-x-generic application-zip application-x-tar application-x-compressed-tar "
        "application-x-xz-compressed-tar application-x-bzip-compressed-tar application-x-zstd-compressed-tar "
        "application-gzip application-x-xz application-x-7z-compressed application-vnd.rar "
        "application-vnd.debian.binary-package application-x-deb application-x-rpm",
    ),
    ("type", "fg", "font-x-generic font-ttf font-otf font-woff application-x-font-ttf application-x-font-otf"),
    (
        "text-align-justify",
        "blue",
        "x-office-document x-office-document-template application-msword application-rtf "
        "application-vnd.oasis.opendocument.text",
    ),
    ("table", "green", "x-office-spreadsheet x-office-spreadsheet-template text-csv"),
    ("chart-pie", "warm", "x-office-presentation x-office-presentation-template"),
    ("cog", "dim", "application-x-executable application-x-sharedlib application-x-object"),
    ("cpu", "dim", "application-x-firmware application-x-appliance"),
    ("file-question-mark", "dim", "unknown application-octet-stream"),
    (
        "disc-3",
        "sea",
        "application-x-cd-image application-x-iso9660-image application-vnd.efi.iso application-x-raw-disk-image",
    ),
    ("badge-check", "green", "application-certificate application-pgp-signature"),
    ("key-round", "warm", "application-pgp-keys application-pgp-encrypted"),
    ("calendar", "accent", "x-office-calendar text-calendar"),
    ("contact", "sea", "x-office-address-book x-office-addressbook text-vcard"),
    ("book-open", "warm", "application-epub+zip application-x-mobipocket-ebook"),
    ("magnet", "accent", "application-x-bittorrent"),
    ("link", "sea", "inode-symlink"),
    ("app-window", "sea", "application-x-desktop"),
    ("database", "blue", "application-vnd.sqlite3 application-x-sqlite3"),
    ("puzzle", "green", "application-x-addon application-x-xpinstall"),
    ("package-search", "yellow", "x-package-repository"),
]

# Status: a large glyph on its own. Glyph, colour, names.
STATUS = [
    ("info", "sea", "dialog-information"),
    ("triangle-alert", "yellow", "dialog-warning software-update-urgent"),
    ("circle-x", "accent", "dialog-error"),
    ("circle-question-mark", "sea", "dialog-question"),
    ("key-round", "warm", "dialog-password"),
    ("image-off", "dim", "image-missing"),
    ("image", "dim", "image-loading"),
    ("user", "sea", "avatar-default"),
    ("bluetooth-connected", "sea", "blueman-active"),
    ("bluetooth-off", "dim", "blueman-disabled"),
    ("shield-check", "green", "security-high"),
    ("shield", "yellow", "security-medium"),
    ("shield-alert", "accent", "security-low"),
]

# Emblems: a glyph on a small round badge. Glyph, colour, names.
EMBLEMS = [
    ("link", "sea", "emblem-symbolic-link"),
    ("lock", "warm", "emblem-readonly emblem-nowrite"),
    ("ban", "accent", "emblem-unreadable emblem-noread"),
    ("users", "sea", "emblem-shared"),
    ("refresh-cw", "sea", "emblem-synchronizing"),
    ("check", "green", "emblem-default emblem-ok"),
    ("star", "yellow", "emblem-favorite"),
    ("triangle-alert", "yellow", "emblem-important"),
    ("monitor", "sea", "emblem-desktop"),
    ("arrow-down-to-line", "sea", "emblem-downloads"),
]

PAGE, FOLD = "{{bg3~fg@0.1}}", "{{bg3~fg@0.34}}"

TRASH = (
    '<path d="M14 21h36l-3 31.5a6 6 0 0 1-6 5.5H23a6 6 0 0 1-6-5.5Z" fill="{{dim~bg@0.25}}"/>'
    '<rect x="10" y="14" width="44" height="8" rx="4" fill="{{dim}}"/>'
    '<path d="M26 29l1 20M38 29l-1 20" stroke="{{bg}}" stroke-opacity=".55" stroke-width="3.2" stroke-linecap="round"/>'
)
TRASH_HEAP = '<path d="M19 16l6-9 8 5 8-5 5 9z" fill="{{fg~bg@0.2}}"/>'
EJECT = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24"><path fill="#bebebe"'
    ' d="M11.2 4.5a1 1 0 0 1 1.6 0l7 9a1 1 0 0 1-.8 1.6H5a1 1 0 0 1-.8-1.6ZM5 18h14a1 1 0 0 1 0 2H5a1 1 0 0 1 0-2Z"/>'
    "</svg>"
)


def placeholder(colour):
    """The template placeholder for a theme colour: {{name}}."""
    return "{{" + colour + "}}"


def short_number(value):
    """A coordinate with at most two decimals and no trailing zeros, to keep the paths small."""
    return f"{value:.2f}".rstrip("0").rstrip(".")


class Maker:
    """Draws the icons from the Lucide package, the Nerd Fonts symbols (for Firefox) and Tern Mono (for letters)."""

    def __init__(self, cache):
        from fontTools.ttLib import TTFont

        self.lucide = cache / "lucide/package"
        self.code = json.loads((self.lucide / "font/codepoints.json").read_text())
        self.font = TTFont(self.lucide / "font/lucide.ttf")
        self.nerd = TTFont(cache / "nerd/SymbolsNerdFontMono-Regular.ttf")
        self.mono = TTFont(cache / "fonts/TernMono-Bold.ttf")

    def stroke(self, name):
        """The inside of a Lucide SVG, on one line."""
        text = (self.lucide / f"icons/{name}.svg").read_text()
        return re.sub(r"\s+", " ", re.search(r"<svg[^>]*>(.*)</svg>", text, re.S)[1]).strip()

    def outline(self, font, codepoint, box, pad=0.0, fit=False):
        """A glyph as one filled path inside a square box. GTK recolours fills, not strokes.

        With fit the glyph's own bounds are centred and scaled to the box less pad on each side;
        otherwise the font's em square fills the box."""
        from fontTools.pens.boundsPen import BoundsPen
        from fontTools.pens.svgPathPen import SVGPathPen
        from fontTools.pens.transformPen import TransformPen

        glyphs = font.getGlyphSet()
        glyph = glyphs[font.getBestCmap()[codepoint]]
        if fit:
            bounds = BoundsPen(glyphs)
            glyph.draw(bounds)
            x0, y0, x1, y1 = bounds.bounds
            k = (box - 2 * pad) / max(x1 - x0, y1 - y0)
            dx = (box - (x1 - x0) * k) / 2 - x0 * k
            dy = (box + (y1 - y0) * k) / 2 + y0 * k
        else:
            k = box / font["head"].unitsPerEm
            dx = 0
            dy = font["hhea"].ascent * k
        pen = SVGPathPen(glyphs, ntos=short_number)
        glyph.draw(TransformPen(pen, (k, 0, 0, -k, dx, dy)))
        return pen.getCommands()

    def mark(self, glyph, color, cx, cy, size, width=2.0):
        """Glyph centred on a point in the given colour.

        "@firefox" is the Firefox logo, and "=" followed by letters spells them out in Tern Mono."""
        if glyph == "@firefox":
            path = self.outline(self.nerd, 0xF269, size, 0.5, True)
            return f'<path transform="translate({cx - size / 2} {cy - size / 2})" d="{path}" fill="{color}"/>'
        if glyph[0] == "=":
            letters = glyph[1:]
            advance, out = size * 0.36, ""
            for i, letter in enumerate(letters):
                x = cx + (i - (len(glyph) - 2) / 2) * advance - size * 0.2
                path = self.outline(self.mono, ord(letter), size * 0.4, 0, True)
                out += f'<path transform="translate({x:.2f} {cy - size * 0.2:.2f})" d="{path}" fill="{color}"/>'
            return out
        k = size / 24
        return (
            f'<g transform="translate({cx - size / 2:g} {cy - size / 2:g}) scale({k:g})" fill="none" stroke="{color}"'
            f' stroke-width="{width:g}" stroke-linecap="round" stroke-linejoin="round">{self.stroke(glyph)}</g>'
        )

    @staticmethod
    def svg(body, box=64):
        size = f'width="{box}" height="{box}" viewBox="0 0 {box} {box}"'
        return f'<svg xmlns="http://www.w3.org/2000/svg" {size}>{body}</svg>'

    def tile(self, glyph, fill, ink, size=36):
        """A rounded square in one colour with the glyph on it in another."""
        rect = f'<rect x="3" y="3" width="58" height="58" rx="16" fill="{fill}"/>'
        return self.svg(rect + self.mark(glyph, ink, 32, 32, size, 2.1))

    def folder(self, glyph):
        shape = (
            '<path d="M6 18a6 6 0 0 1 6-6h12.2a6 6 0 0 1 4.4 1.9L32 17.5h20a6 6 0 0 1 6 6V46a6 6 0 0 1-6 6H12'
            'a6 6 0 0 1-6-6Z" fill="{{sea~bg@0.42}}"/>'
            '<rect x="6" y="23" width="52" height="30" rx="6" fill="{{sea~bg@0.12}}"/>'
        )
        return self.svg(shape + (self.mark(glyph, "{{sea~bg@0.72}}", 32, 38, 20, 2.6) if glyph else ""))

    def page(self, glyph, hue):
        sheet = (
            f'<path d="M12 11a6 6 0 0 1 6-6h19l15 15v33a6 6 0 0 1-6 6H18a6 6 0 0 1-6-6Z" fill="{PAGE}"/>'
            f'<path d="M37 5l15 15H41a4 4 0 0 1-4-4Z" fill="{FOLD}"/>'
        )
        return self.svg(sheet + self.mark(glyph, placeholder(hue), 32, 38, 32 if glyph[0] == "=" else 25, 2.3))

    def symbol(self, glyph, size, fill):
        """A Lucide glyph as a single filled path, size pixels square."""
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24">'
            f'<path fill="{fill}" d="{self.outline(self.font, self.code[glyph], 24)}"/></svg>'
        )

    def themed(self):
        """Icons whose colours follow the theme: {path: svg template}."""
        out = {}
        for glyph, hue, names in APPS:
            for name in names.split():
                out[f"apps/{name}"] = self.tile(glyph, placeholder(hue), "{{bg}}", 38 if glyph == "@firefox" else 35)
        for name, glyph in QUIET.items():
            out[f"apps/{name}"] = self.tile(glyph, "{{bg3}}", "{{fg}}", 33)
        for name, glyph in FOLDERS.items():
            out[f"places/{name}"] = self.folder(glyph)
        for name, heap in (("user-trash", ""), ("user-trash-full", TRASH_HEAP)):
            out[f"places/{name}"] = self.svg(heap + TRASH)
        for name, glyph in DEVICES.items():
            out[f"devices/{name}"] = self.tile(glyph, "{{bg3}}", "{{sea}}", 36)
        for glyph, hue, names in FILES:
            for name in names.split():
                out[f"mimetypes/{name}"] = self.page(glyph, hue)
        for glyph, hue, names in STATUS:
            for name in names.split():
                out[f"status/{name}"] = self.svg(self.mark(glyph, placeholder(hue), 32, 32, 58))
        for glyph, hue, names in EMBLEMS:
            badge = '<circle cx="32" cy="32" r="30" fill="{{bg2}}"/>'
            for name in names.split():
                out[f"emblems/{name}"] = self.svg(badge + self.mark(glyph, placeholder(hue), 32, 32, 38, 2.8))
        # GTK menus and older apps ask for these by their plain names
        taken = {path.split("/")[1] for path in out}
        for name, glyph in SYMBOLS.items():
            if name not in taken:
                out[f"actions/{name}"] = self.symbol(glyph, 24, "{{fg}}")
        return out

    def symbolic(self):
        """The -symbolic icons, in the grey GTK recolours."""
        out = {name: self.symbol(glyph, 16, "#bebebe") for name, glyph in SYMBOLS.items()}
        out["media-eject"] = EJECT
        return out

    def check(self):
        """Stop the build if a glyph the tables ask for is not in this Lucide."""
        used = (
            set(SYMBOLS.values())
            | set(QUIET.values())
            | set(DEVICES.values())
            | {glyph for glyph in FOLDERS.values() if glyph}
            | {glyph for table in (APPS, FILES, STATUS, EMBLEMS) for glyph, *_ in table if glyph[0] not in "@="}
        )
        missing = sorted(
            glyph for glyph in used if glyph not in self.code or not (self.lucide / f"icons/{glyph}.svg").exists()
        )
        if missing:
            sys.exit(f"missing lucide glyphs: {missing}")
