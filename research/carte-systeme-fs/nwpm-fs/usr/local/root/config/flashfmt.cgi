#!/bin/sh

### NEW MTD IMPLEMENTATION: 
### Display a warning and exit!
pagetitle="pCOLinux FlashDisk Format utility"

cat << EOF
<html>
<title>$pagetitle</title>"
`cat carel.inc.html`
<h1>$pagetitle</h1><hr>
This function is now obsolete.<br>
You should never format the flashdisk, unless really necessary.<br>
To do so, switch to EMERGENCY runlevel from main admin page.<br><br><br>
<p><hr><a href=/config/adminpage.html>Back to admin page.</a>
</html>
EOF
exit 0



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



if [ "$QUERY_STRING" = "flash=yes" ]; then
    echo "flash_format" > /dev/httpsvc
	echo "<html>"
	cat carel.inc.html
    echo "<h1>$pagetitle</h1><hr>"
    echo "<p><p><h3>Flashdisk format report:</h3><pre>"
	cat /dev/httpsvcrep
    echo "</pre><p><hr><a href=/config/adminpage.html>Back to admin page.</a>"
    echo "</html>"
    exit 0
fi

if [ "$QUERY_STRING" != "" ]; then
    echo "<html>"
	cat carel.inc.html
    echo "<h1>$pagetitle</h1><hr>"
    echo "<p><p><h3>Operation aborted</h3>"
    echo "<p><hr><a href=/config/adminpage.html>Back to admin page.</a>"
    echo "</html>"
    exit 0
fi

echo "
<html>
<title>$pagetitle</title>"
cat carel.inc.html
echo "<h1>$pagetitle</h1><hr>
<p><p>
<b>
WARNING: All user web pages will be lost.
</b><p>
<form>
<p><h4>System flashdisk format:</h4>
<table>"
echo $(param_html_sel "Are you sure you want to format the system flashdisk ?" "flash" "flash" "no" "No" "yes" "Yes")
echo "
</table>
<p>
<input type=\"submit\" value=\"Submit\">
</form>
<p><hr><a href=/config/adminpage.html>Back to admin page.</a>
</html>

"
