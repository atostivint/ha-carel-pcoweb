#!/bin/sh

date=`date -u '+%a, %d %b %Y %H:%M:%S %Z'`

cat << EOF
Content-type: text/html
Expires: $date

EOF
#echo "<html><title>WEB Environment variables</title>"
cat carel.inc.html
echo "<h1>WEB Environment variables</h1>"
echo "<pre>"
echo '<b>Date:</b>'
date
echo
echo '<b>Id:</b>'
id
echo
echo '<b>Env:</b>'
set | grep -v \_=
echo
if [ "$CONTENT_LENGTH" != "" ] ; then
    if [ "$CONTENT_LENGTH" -ne 0 ] ; then
	echo 'Input:'
	echo
	dd bs=1 count=$CONTENT_LENGTH
	echo
    fi
fi
echo "</pre>"
cat carel.bottom.html
