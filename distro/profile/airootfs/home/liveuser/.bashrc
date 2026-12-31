# ~/.bashrc for NSNTR Linux
# If not running interactively, don't do anything
[[ $- != *i* ]] && return

alias ls='ls --color=auto'
alias grep='grep --color=auto'
alias diff='diff --color=auto'
alias ip='ip -color=auto'

# NSNTR Linux aliases
alias ll='lsd -la' 2>/dev/null || alias ll='ls -la'
alias la='lsd -a' 2>/dev/null || alias la='ls -a'
alias l='lsd -l' 2>/dev/null || alias l='ls -l'
alias lt='lsd --tree' 2>/dev/null || true
alias cat='bat' 2>/dev/null || true

# Pacman aliases
alias pacup='sudo pacman -Syu'
alias pacin='sudo pacman -S'
alias pacrem='sudo pacman -Rns'
alias pacsearch='pacman -Ss'
alias pacinfo='pacman -Si'

# System aliases
alias sysup='sudo pacman -Syu && flatpak update 2>/dev/null || true'
alias sysinfo='fastfetch'

PS1='[\u@\h \W]\$ '

# Run fastfetch on terminal startup
if command -v fastfetch &>/dev/null; then
    fastfetch
fi
