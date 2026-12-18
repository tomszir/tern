# shellcheck shell=bash
# Super+C and Super+V copy and paste in any app, and the terminal takes the keys they send.
keys=~/.config/sway/keys.conf
# shellcheck disable=SC2016 # $mod is sway's, not the shell's
if [[ -e $keys ]] && ! grep -qE '^bindsym (--no-repeat )?\$mod\+[cv] ' "$keys"; then
  cat >> "$keys" << 'KEYS'

# @ Copy, in any app
# Ctrl+Insert and Shift+Insert mean copy and paste in terminals, GTK apps and Firefox alike. tern press
# types them on Tern's own keyboard, kept apart from the real ones so the Super you hold doesn't
# reach the app with them.
bindsym --no-repeat $mod+c exec tern press ctrl+insert
# @ Paste, in any app
bindsym --no-repeat $mod+v exec tern press shift+insert
seat * keyboard_grouping none
KEYS
fi

# Only foot settings still at Tern's old defaults change; edited ones are left alone.
foot=~/.config/foot/foot.ini
[[ -e $foot ]] || exit 0
if grep -qx 'clipboard-paste=Control+Shift+v XF86Paste' "$foot" && ! grep -q '^primary-paste=' "$foot"; then
  sed -i \
    -e 's/^clipboard-copy=Control+Shift+c XF86Copy$/clipboard-copy=Control+Shift+c Control+Insert XF86Copy/' \
    -e 's/^clipboard-paste=Control+Shift+v XF86Paste$/clipboard-paste=Control+Shift+v Shift+Insert XF86Paste\nprimary-paste=none/' \
    "$foot"
fi
