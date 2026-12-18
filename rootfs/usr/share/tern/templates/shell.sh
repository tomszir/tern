# Colours for gum, ls, fzf-style tools and the on-screen keyboard.
# shellcheck shell=bash
export GUM_CHOOSE_CURSOR_FOREGROUND="{{accent}}" GUM_CHOOSE_SELECTED_FOREGROUND="{{accent}}" GUM_CHOOSE_HEADER_FOREGROUND="{{dim}}" GUM_CHOOSE_ITEM_FOREGROUND="{{fg}}"
export GUM_FILTER_INDICATOR_FOREGROUND="{{accent}}" GUM_FILTER_MATCH_FOREGROUND="{{accent}}" GUM_FILTER_HEADER_FOREGROUND="{{dim}}" GUM_FILTER_PROMPT_FOREGROUND="{{accent}}" GUM_FILTER_CURSOR_TEXT_FOREGROUND="{{fg}}"
export GUM_INPUT_PROMPT_FOREGROUND="{{accent}}" GUM_INPUT_CURSOR_FOREGROUND="{{accent}}" GUM_INPUT_HEADER_FOREGROUND="{{dim}}" GUM_INPUT_PLACEHOLDER_FOREGROUND="{{brblack}}"
export GUM_CONFIRM_PROMPT_FOREGROUND="{{fg}}" GUM_CONFIRM_SELECTED_BACKGROUND="{{sel}}" GUM_CONFIRM_SELECTED_FOREGROUND="{{selfg}}" GUM_CONFIRM_UNSELECTED_BACKGROUND="{{bg3}}" GUM_CONFIRM_UNSELECTED_FOREGROUND="{{fg}}"
export GUM_INPUT_SHOW_HELP=false GUM_CHOOSE_SHOW_HELP=false GUM_CONFIRM_SHOW_HELP=false
export GUM_SPIN_SPINNER_FOREGROUND="{{accent}}" GUM_SPIN_TITLE_FOREGROUND="{{fg}}"
export TERN_ACCENT="{{accent}}" TERN_DIM="{{dim}}" TERN_FG="{{fg}}" TERN_SEA="{{sea}}" TERN_LINE="{{line}}" TERN_SEL="{{sel}}"
# shellcheck disable=SC2034 # read by tern osk, which sources this file
TERN_OSK_ARGS="--bg {{bg:hex}} --fg {{bg3:hex}} --fg-sp {{bg2:hex}} --press {{sel:hex}} --press-sp {{sel:hex}} --swipe {{sel:hex}} --swipe-sp {{sel:hex}} --text {{fg:hex}} --text-sp {{dim:hex}} -R {{radius}}"
