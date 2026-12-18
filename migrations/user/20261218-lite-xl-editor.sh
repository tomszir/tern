# shellcheck shell=bash
# Super+Shift+N opens Lite XL instead of Mousepad, with Tern's colours and fonts.
keys=~/.config/sway/keys.conf
if [[ -e $keys ]]; then
  # shellcheck disable=SC2016 # $mod is sway's, not the shell's
  sed -i 's/^bindsym \$mod+Shift+n exec mousepad$/bindsym $mod+Shift+n exec lite-xl/' "$keys"
fi
if [[ ! -e ~/.config/lite-xl/init.lua ]]; then
  install -Dm644 /etc/skel/.config/lite-xl/init.lua ~/.config/lite-xl/init.lua
fi
