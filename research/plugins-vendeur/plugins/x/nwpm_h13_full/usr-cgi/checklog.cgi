#!/bin/bash

echo -ne "Content-type: text/html\r\nCache-Control: no-cache\r\nExpires: -1\r\n\r\n"

cat ../http/index/carel.inc.html

cat << EOT
<div>
<font style="font-weight: bold; font-size: 16px">Logger status:</font>
<font style="color: #FF0000; font-size: 18px">
EOT

if [ -z "$(/sbin/pidof logger)" ]; then
  echo "Logger not running."
else
  if [ -f /tmp/log_status ]; then
    cat /tmp/log_status
  else
    echo "Logger not configured or system clock not set correctly."
  fi
fi

cat << EOT
</font>
</div>
<div style="padding-top: 20px"><font style="font-weight: bold; font-size: 16px">Free space available:</font>
<pre style="color: #000000">
EOT

df -hP /usr/local/root/flash

cat << EOT
</pre>
</div>
EOT

cat ../http/index/carel.bottom.html