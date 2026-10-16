#!/bin/sh

subdir=$1

if [ "$UID" != "48" ]; then
    echo $UID
    cat baduser.err.html
    exit 1
fi

if ! test -d "$subdir"; then
    cat badarg.err.html
    exit 1
fi

echo "<html>"
cat carel.inc.html
echo "
<H3>Password change result:</H3>
<br>
$UID
<br>
$(cat /var/log/pwdchg)
</html>
"

