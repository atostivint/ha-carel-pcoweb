#!/bin/bash

output=$(ps auxf)
log=$(tail -n 100 /var/log/messages)

cat << EOT

<html>
<body>
<h1>Process</h1>
<pre>$output</pre>
<h1>Last logged</h1>
<pre>$log</pre>
</body>
</html>
EOT
