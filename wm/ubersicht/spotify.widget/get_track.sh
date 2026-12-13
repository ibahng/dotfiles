#!/bin/bash

if ! /usr/bin/pgrep -x Spotify >/dev/null; then
  echo "not running"
  exit 0
fi

if result=$(/usr/bin/osascript 2>&1 << 'EOF'
tell application "Spotify"
  if not (exists current track) then return "no track"
  set t to name of current track
  set ar to artist of current track
  set al to album of current track
  set pos to player position
  set dur to duration of current track
  set isPlaying to (player state is playing)
  return t & "|" & ar & "|" & al & "|" & (isPlaying as text) & "|" & (pos as text) & "|" & (dur as text)
end tell
EOF
); then
  printf '%s\n' "$result"
else
  printf 'error|%s\n' "$(printf '%s' "$result" | tr '\n' ' ')"
fi

