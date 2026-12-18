# Tern shell
# shellcheck shell=bash

# Only interactive shells want the rest.
case $- in
  *i*) ;;
  *) return ;;
esac

HISTCONTROL=ignoreboth HISTSIZE=20000 HISTFILESIZE=40000
shopt -s histappend checkwinsize globstar autocd 2> /dev/null
export EDITOR=micro VISUAL=micro PAGER=less LESS=-RFi MICRO_TRUECOLOR=1
[ -r ~/.config/tern/current/shell.sh ] && . ~/.config/tern/current/shell.sh
[ -r /usr/share/bash-completion/bash_completion ] && . /usr/share/bash-completion/bash_completion
export LS_COLORS='di=1;34:ln=36:ex=32:pi=33:so=35:bd=33:cd=33:or=31:mi=31:*.tar=33:*.gz=33:*.zip=33:*.xz=33:*.jpg=35:*.png=35:*.mp4=35:*.mp3=35:*.pdf=31'
# foot shows the sixel logo from the fastfetch config; other terminals get the text one.
[ "$TERM" = foot ] || alias fastfetch='fastfetch --logo-type file-raw --logo ~/.config/tern/current/logo.ans'
alias ls='ls --color=auto --group-directories-first' ll='ls -lh' la='ls -lhA' grep='grep --color=auto' ..='cd ..' ...='cd ../..' fetch=fastfetch e=micro

_prompt() {
  local status=$? branch
  branch=$(git symbolic-ref --short HEAD 2> /dev/null)
  PS1='\n\[\e[1;34m\]\w\[\e[0m\]'
  if [ "$branch" ]; then
    PS1+=" \[\e[35m\]$branch\[\e[0m\]"
  fi
  if [ "$SSH_CONNECTION" ]; then
    PS1="\n\[\e[33m\]\h\[\e[0m\] ${PS1:2}"
  fi
  if [ "$status" = 0 ]; then
    PS1+=' \[\e[1;32m\]›\[\e[0m\] '
  else
    PS1+=' \[\e[1;31m\]›\[\e[0m\] '
  fi
}
PROMPT_COMMAND=_prompt
[ -r ~/.bashrc.local ] && . ~/.bashrc.local
