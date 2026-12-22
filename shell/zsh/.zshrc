# The next line updates PATH for the Google Cloud SDK.
if [ -f '/Users/ingyubahng/google-cloud-sdk/path.zsh.inc' ]; then . '/Users/ingyubahng/google-cloud-sdk/path.zsh.inc'; fi

# The next line enables shell command completion for gcloud.
if [ -f '/Users/ingyubahng/google-cloud-sdk/completion.zsh.inc' ]; then . '/Users/ingyubahng/google-cloud-sdk/completion.zsh.inc'; fi

export PATH="\
$HOME/edirect:\
$HOME/bin:\
$HOME/.local/bin:\
$HOME/.local/share/bob/nvim-bin:\
$PATH"

# ALIASES ==========================================================================================
alias lg='lazygit'
alias oc='opencode'
alias rankdisk='sudo du -sh ./* | sort -rh'
alias mydesk='yazi ~/myDesktop'
alias wall='yazi ~/Pictures/Wallpapers'
alias dst='dsh --profile dsh-tui'
alias clc='claude'

# NAVIGATION SHORTCUTS =============================================================================
for func in career notepad tutor models sandbox research ibahng dotfiles finflux finforge biohelix vault; do
  unalias $func 2>/dev/null
done

ibahng() { cd ~/ibahng-com && nvim }
dotfiles() { cd ~/dotfiles && nvim }
vault() { cd ~/Workspaces/vault && nvim }
tutor() { cd ~/Workspaces/tutor && nvim }
notepad() { cd ~/Workspaces && nvim notepad.txt }
sandbox() { cd ~/Workspaces/.sandbox && nvim }

career() {cd ~/Workspaces/career && nvim }

research() { cd ~/Research && nvim }

finflux() { cd ~/Workspaces/.finflux && nvim }
media() { cd ~/Workspaces/media && nvim }
# finforge() { cd ~/Workspaces/finforge && nvim }
# biohelix() { cd ~/Workspaces/biohelix && nvim }
# models() { cd ~/Workspaces/models && nvim }

# set history 
HISTFILE=~/.zsh_history
HISTSIZE=5000
SAVEHIST=100000


# Set name of the theme to load --- if set to "random", it will
# load a random theme each time oh-my-zsh is loaded, in which case,
# to know which specific one was loaded, run: echo $RANDOM_THEME
# See https://github.com/ohmyzsh/ohmyzsh/wiki/Themes
ZSH_THEME="bureau"

# Set list of themes to pick from when loading at random
# Setting this variable when ZSH_THEME=random will cause zsh to load
# a theme from this variable instead of looking in $ZSH/themes/
# If set to an empty array, this variable will have no effect.
# ZSH_THEME_RANDOM_CANDIDATES=( "robbyrussell" "agnoster" )

# Uncomment the following line to use case-sensitive completion.
# CASE_SENSITIVE="true"

# Uncomment the following line to use hyphen-insensitive completion.
# Case-sensitive completion must be off. _ and - will be interchangeable.
# HYPHEN_INSENSITIVE="true"

# Uncomment one of the following lines to change the auto-update behavior
# zstyle ':omz:update' mode disabled  # disable automatic updates
# zstyle ':omz:update' mode auto      # update automatically without asking
zstyle ':omz:update' mode reminder  # just remind me to update when it's time

# Uncomment the following line to change how often to auto-update (in days).
zstyle ':omz:update' frequency 14

# Uncomment the following line if pasting URLs and other text is messed up.
# DISABLE_MAGIC_FUNCTIONS="true"

# Uncomment the following line to disable colors in ls.
# DISABLE_LS_COLORS="true"

# Uncomment the following line to disable auto-setting terminal title.
# DISABLE_AUTO_TITLE="true"

# Uncomment the following line to enable command auto-correction.
# ENABLE_CORRECTION="true"

# Uncomment the following line to display red dots whilst waiting for completion.
# You can also set it to another string to have that shown instead of the default red dots.
# e.g. COMPLETION_WAITING_DOTS="%F{yellow}waiting...%f"
# Caution: this setting can cause issues with multiline prompts in zsh < 5.7.1 (see #5765)
# COMPLETION_WAITING_DOTS="true"

# Uncomment the following line if you want to disable marking untracked files
# under VCS as dirty. This makes repository status check for large repositories
# much, much faster.
# DISABLE_UNTRACKED_FILES_DIRTY="true"

# Uncomment the following line if you want to change the command execution time
# stamp shown in the history command output.
# You can set one of the optional three formats:
# "mm/dd/yyyy"|"dd.mm.yyyy"|"yyyy-mm-dd"
# or set a custom format using the strftime function format specifications,
# see 'man strftime' for details.
HIST_STAMPS="mm/dd/yyyy"

# Would you like to use another custom folder than $ZSH/custom?
# ZSH_CUSTOM=/path/to/new-custom-folder

# Which plugins would you like to load?
# Standard plugins can be found in $ZSH/plugins/
# Custom plugins may be added to $ZSH_CUSTOM/plugins/
# Example format: plugins=(rails git textmate ruby lighthouse)
# Add wisely, as too many plugins slow down shell startup.
plugins=(
    git
  )

# source for autocompletion and syntax highlighting
source /Users/ingyubahng/.oh-my-zsh/custom/plugins/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh
source /Users/ingyubahng/.oh-my-zsh/custom/plugins/zsh-autosuggestions/zsh-autosuggestions.zsh
# User configuration

# export MANPATH="/usr/local/man:$MANPATH"

# You may need to manually set your language environment
export LANG=en_US.UTF-8

# Preferred editor for local and remote sessions
export EDITOR='nvim'

# Compilation flags
# export ARCHFLAGS="-arch x86_64" # big pickle recommends to just delete this line entirely

# Set personal aliases, overriding those provided by oh-my-zsh libs,
# plugins, and themes. Aliases can be placed here, though oh-my-zsh
# users are encouraged to define aliases within the ZSH_CUSTOM folder.
# For a full list of active aliases, run `alias`.
#
# Example aliases
# alias zshconfig="mate ~/.zshrc"
# alias ohmyzsh="mate ~/.oh-my-zsh"

ZSH_CACHE_DIR=$HOME/.cache/oh-my-zsh
if [[ ! -d $ZSH_CACHE_DIR ]]; then
  mkdir $ZSH_CACHE_DIR
fi

source ~/.oh-my-zsh/oh-my-zsh.sh
# source /usr/share/nvm/init-nvm.sh
source /opt/homebrew/share/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh
source /Users/ingyubahng/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh

[ -f $HOME/dotfiles/zshrc/.zshrc_secrets ] && source ~/dotfiles/zshrc/.zshrc_secrets

# Added by Antigravity CLI installer
export PATH="/Users/ingyubahng/.local/bin:$PATH"

# Completion for prompt CLI
_prompt_completion() {
  local -a subcmds
  subcmds=("list:List available prompts" "show:Print prompt to terminal")

  if (( CURRENT == 2 )); then
    local prompts_dir="$HOME/dotfiles/shell/prompts"
    local -a prompt_files
    if [[ -d "$prompts_dir" ]]; then
      prompt_files=("${(@f)$(find "$prompts_dir" -maxdepth 1 -type f -exec basename {} \; | sed -E 's/\.(md|txt)$//')}")
    fi
    _describe 'command or prompt' subcmds -- prompt_files
  elif (( CURRENT == 3 )); then
    case "$words[2]" in
      show)
        local prompts_dir="$HOME/dotfiles/shell/prompts"
        local -a prompt_files
        if [[ -d "$prompts_dir" ]]; then
          prompt_files=("${(@f)$(find "$prompts_dir" -maxdepth 1 -type f -exec basename {} \; | sed -E 's/\.(md|txt)$//')}")
          _describe 'prompt' prompt_files
        fi
        ;;
    esac
  fi
}
compdef _prompt_completion prompt

# Completion for preview CLI
_preview_completion() {
  local -a subcmds
  subcmds=("list:List available preview labs")

  if (( CURRENT == 2 )); then
    local labs_dir="${MEDIA_REPO_DIR:-$HOME/Workspaces/media}/_presets/preview_labs"
    local -a lab_names
    if [[ -d "$labs_dir" ]]; then
      lab_names=("${(@f)$(find "$labs_dir" -maxdepth 1 -type f -name 'preview_*.py' -exec basename {} \; | sed -E 's/^preview_//; s/\.py$//' | sort)}")
    fi
    _describe 'command or preview lab' subcmds -- lab_names
  fi
}
compdef _preview_completion preview
