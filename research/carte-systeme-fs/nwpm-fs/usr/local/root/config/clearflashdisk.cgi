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
    local curval='yes_keepnet'
    test -f $infile && $(getparam "$name" < $infile)
    echo -e "<tr>\n<td>$tit</td>\n</tr>\n<tr>\n<td><select name=\"$name\">"
    while [ "$listval" != "" ]; do
        echo -n "<option value=\"$listval\""
	test "$listval" = "$curval" && echo " selected"
	echo ">$listlab</option>"
	shift
	shift
	listval=$4
	listlab=$5
    done
    echo -e "</select></td>\n</tr>"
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

pagetitle="pCOWeb FlashDisk clean utility"


if [ "$QUERY_STRING" = "flash=yes_all" ]; then
    echo "clear_all" > /dev/httpsvc
    cat result.html | /usr/local/root/pcotagfilt
    exit 0
fi

if [ "$QUERY_STRING" = "flash=yes_keepnet" ]; then
    echo "clear_keepnet" > /dev/httpsvc
    cat result.html | /usr/local/root/pcotagfilt
    exit 0
fi

if [ "$QUERY_STRING" != "" ]; then
    echo "clear_abort" > /dev/httpsvc
    cat result.html | /usr/local/root/pcotagfilt
    exit 0
fi

cat carel.inc.html

echo "
<h1 style=\"text-align: center\">pCOWeb Restore Utility</h1>
<br>
<div style=\"margin-left: 20px; margin-top: 10px\">WARNING: All user files and configurations will be lost.</div>
<form style=\"padding-left: 20px\" method=\"GET\" action=\"/config/clearflashdisk.cgi\">
<table>"
echo $(param_html_sel "Are you sure you want delete all user files and settings? " "flash" "flash" "clear_abort" "No"  "yes_all" "Yes, delete all." "yes_keepnet" "Yes, but keep network configuration.")
echo "
</table>
<input style=\"width: 100px; margin-left: 20px; margin-top: 10px\" type=\"submit\" value=\"Submit\">
</form>
</div>

<div style=\"text-decoration: none; padding-left: 10px; padding-bottom: 10px; border: 0px none 0; vertical-align: bottom; text-align: center; text-decoration: none;\">
  <a href=\"javascript:window.close();\">Close Window</a>
</div>

</body>
</html>
"
