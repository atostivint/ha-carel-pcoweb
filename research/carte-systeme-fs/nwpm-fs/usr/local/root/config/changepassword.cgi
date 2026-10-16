#!/bin/sh

if [ "$QUERY_STRING" = "" ]; then
    #  Show the directory tree
    cat carel.inc.html
    tree=$(find /usr/local/root/http/ -type d -printf "%p|")
    #echo "<div style='padding: 10px; border: 0px none 0; font-size: 14px;'>"
    echo "<div id='list-menu' style='margin: 0; border: 0'>"
    echo "<div style='font-size: 14px; padding-left: 20px'>Select the directory where you want to insert a password</div>"
    echo "<ul>"
    echo "  <li style='list-style-type: none; list-style-image: none; padding-top: 10px; border: 0px; margin: 0px; font-weight: bold; color: #000000'>Directories list</li>"
    echo "</ul>"
    p="/usr/local/root/http"
    echo "<div style='padding-left: 20px'>"
    echo "<ul>"
    echo "  <li><a href='/config/$0?dir=$p'>  pCOWeb Main</a></li>"
    p=${tree%%"|"*}
    tree=${tree#*"|"}

    #logdirs=$( find /usr/local/root/http/log -type d -printf " -a \""\$p\"" != %p")

    while [ "$p" != "" ]; do
	if [ "$p" != "/usr/local/root/http/index_img" -a "$p" != "/usr/local/root/http/"  -a "$p" != "/usr/local/root/http/.ssh" ]; then
		echo "  <li><a href='/config/$0?dir=$p'> ${p#*'/usr/local/root/http/'}</a></li>"
	fi
	p=${tree%%"|"*}
	tree=${tree#*"|"}
    done
    echo "</ul>"
    echo "</div>"
    echo "</div>"
    echo "<div style='text-decoration: none; padding-left: 10px; padding-bottom: 10px; border: 0px none 0; vertical-align: bottom; text-align: center; text-decoration: none;'>"
    echo "<a href='javascript:window.close();'>Close Window</a>"
    echo "</div>"
    echo "</body>"
    echo "</html>"
    exit 0
fi

cmd=${QUERY_STRING%"="*}
if [ "$cmd" = "dir" ]; then
    cat carel.inc.html
    echo "<script type='text/javascript'>"
    echo "var chgpath='${QUERY_STRING#*"="}'"
    echo "</script>"
    cat chgpwd.inc.html
    exit 0
fi

if [ "$cmd" = "do" ]; then
    nameandpath=${QUERY_STRING#*'='}
#    nameandpath=${nameandpath%'&'*}
#    npwd=${QUERY_STRING##*'&'}
    echo "do_passwd" > /dev/httpsvc
    echo "$nameandpath" > /dev/htpasswd
#    sleep 1
#    echo "$npwd" > /dev/htpasswd
    res=$?
    debug="1"
    cat carel.inc.html
	echo "<H1>Password modification result</H1><hr><p>"
    if [ "$res" != "0" ]; then
	echo "<H2>Error on sending command</h2>"
    else
	echo "<h3>"
	msgres=$(cat /dev/httpsvcrep)
	msgres=${msgres##*"Adding "}
	if [ "${msgres%' '*}" = "password for" ]; then
	    echo $msgres ": Successfully set."
	    debug=""
	else
	    echo $msgres
	fi
	echo "</h3>"
    	echo "<div style='vertical-align: bottom; text-align: center;'><a href='javascript:window.close();'>Close Window</a></div>"
	echo "</div>"
	echo "</body>"
	echo "</html>"
    fi
    if [ "$debug" = "1" ]; then
        echo "<p><p><pre>"
	echo "debug:"
        echo "msgres: $msgres, '${msgres%' '*}'"
        echo "nameandpath=$nameandpath"
        echo "npwd=$npwd"
        echo "res=$res"
        echo "</pre>"
    	echo "<div style='vertical-align: bottom; text-align: center;'><a href='javascript:window.close();'>Close Window</a></div>"
	echo "</div>"
	echo "</body>"
	echo "</html>"
    fi
    exit 0
fi

echo "
<html>
<H3>Unknown query</H3>
<p><pre>
result=$QUERY_STRING
</pre>
<div style='vertical-align: bottom; text-align: center;'><a href='javascript:window.close();'>Close Window</a></div>
</div>
</body>
</html>
"
