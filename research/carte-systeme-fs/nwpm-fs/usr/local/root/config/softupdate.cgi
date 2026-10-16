#!/bin/sh

function param_html_in(){
    local tit=$1
    local name=$2
    local infile=$3
    echo "<tr><td>$tit</td><td><input type=\"text\" name=\"$name\" value="$(getparam "$name" < $infile)"></td></tr>"
}

function param_html_sel(){
    local tit=$1
    local name=$2
    local infile=$3
    local listval=$4
    local listlab=$5
    local curval='##'
    test -f $infile && $(getparam "$name" < $infile)
    echo "<tr><td>$tit</td><td><select name=\"$name\">"
    while [ "$listval" != "" ]; do
        echo -n "<option value=\"$listval\""
	test "$listval" = "$curval" && echo " selected"
	echo ">$listlab"
	shift
	shift
	listval=$4
	listlab=$5
    done
    echo "</select></td></tr>"
}


function getparam(){
    IFS=""
    key=$1
    while read ln; do
	k=${ln%%'='*}
	val=${ln#*'='}
	if [ "$k" = "$key" ]; then
	    echo $val
	    return 1
	fi
    done

    return 0
}

pagetitle="pCOWeb SNMP Software Update Page"


if [ "$QUERY_STRING" = "flash=app" -o "$QUERY_STRING" = "flash=fdisk" -o "$QUERY_STRING" = "flash=frmw" ]; then
	subdir=${QUERY_STRING##*'='}
    echo "<html>"
    echo "<title>$pagetitle</title><hr>"
	cat carel.inc.html
    echo "<h1>$pagetitle</h1><hr>"
    echo "<p><p><h3>Ready to update software:</h3>"
    echo '<p>The WEB Server has been stopped to avoid flash access during ftp data transfers.'
    echo '<p>Now copy the file "romapps.img" to the ftp page at this link<br>(you will need to supply the superuser root password):'
    echo "<p><a href=\"ftp://root@$HTTP_HOST/dev/images/$subdir\">FTP Directory</a>"
    echo "<p><hr><a href=/config/adminpage.html>Back to admin page.</a>"
    echo "</html>"
    echo "system_upgrade" > /dev/httpsvc
    exit 0
fi

if [ "$QUERY_STRING" != "app" -a "$QUERY_STRING" != "fdisk" -a "$QUERY_STRING" != "frmw" ]; then
    echo "<html>"
    echo "<title>$pagetitle</title><hr>"
	cat carel.inc.html
    echo "<h1>$pagetitle</h1><hr>"
    echo "<p><p><h3>Operation aborted</h3>"
    echo "<p><hr><a href=/config/adminpage.html>Back to admin page.</a>"
    echo "</html>"
    exit 0
fi

echo "<html><title>$pagetitle</title>"
cat carel.inc.html
echo "
<h1>$pagetitle</h1><hr>
<p><p>
To update the system flash, the system needs to stop some services,
like WEB Server and other daemons. After having written the binary image,
the system must be restarted.
<p>
<b>
WARNING: Be sure to keep the device powered during the flash update operation.<br>
System crash during flash update will broken the device forever.
</b>
<p>
<form>
<p><h4>System flash update:</h4>
<table>"
echo $(param_html_sel "Are you sure you want to update the system flash ?" "flash" "flash" "no" "No" "$QUERY_STRING" "Yes")
echo "
</table>
<p>
<input type=\"submit\" value=\"Submit\">
</form>
<p><hr><a href=/config/adminpage.html>Back to admin page.</a>
</html>

"
