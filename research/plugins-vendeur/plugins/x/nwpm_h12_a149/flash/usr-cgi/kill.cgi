#!/bin/bash

app=""
sig=""
text=""

#if [ "$1" != "" ]; then
#    QUERY_STRING="$1"
    #echo $QUERY_STRING
#fi

if [ "$QUERY_STRING" != "" ]; then
        #tmp=${QUERY_STRING%"&"}
        tmp=$QUERY_STRING

        first=${tmp%%&*}
        second=${tmp#$first&*}
        second=${second%&*}
        third=${tmp#*$second&*}

        for i in $first $second $third; do

            cmd=${i%%=*}

            #if [ "$cmd" = "?app" ]; then
                #app=${i##*=}
            #fi

            if [ "$cmd" = "app" ]; then
                app=${i##*=}
            fi

            if [ "$cmd" = "sig" ]; then
                sig=${i##*=}
            fi

            if [ "$cmd" = "text" ]; then
                text=${i##*=}
            fi
        done
fi

#echo "VARIABILI=$tmp $first $second $third $app $sig $text"
echo -e "\tFIRST:$first\n\tSECOND:$second\n\tTHIRD:$third\n\tAPP:$app\n\tSIG:$sig\n\tTEXT:$text"

if [ "$REQUEST_METHOD" = "POST" ]; then
        read QUERY_STRING
        REQUEST_METHOD=GET
        export REQUEST_METHOD
        export QUERY_STRING
fi

export app
export sig
export text

#exit

if [ "$app" = "" -o "$sig" = "" ]; then
cat "../http/index/carel.inc.html"

echo "
<!DOCTYPE html PUBLIC "-//W3C//DTD HTML 4.01 Transitional//EN">
<html>
  <head>
    <meta content="text/html; charset=ISO-8859-15" http-equiv="content-type">
    <link rel="stylesheet" href="../http/style/style.css" type="text/css">
    <title>Download Log from pCOWeb</title>
  </head>
<center>
<h1>Error: You should specify an application name an a signal name</h1><br>"
echo -e "<div>FIRST:$first<br>SECOND:$second<br>THIRD:$third<br>tAPP:$app<br>SIG:$sig<br>TEXT:$text</div>"
echo "
<div>
  <div style=\"vertical-align: bottom; text-decoration: none;\">
  <a href=\"javascript:window.close();\">Close Window</a>
</div>
</center>
</body>
</html>"
exit -1
fi

cat "carel.inc.html"
echo "<center>"

text_screen=$(echo $text | busybox sed 's/%20/\ /g')

if [ "$text" != "" ]; then
        echo "<h1>$text_screen</h1><br>"
else
        echo "<h1>Killing $app with signal $sig.. please wait..</h1><br>"
fi
echo "<pre>"
echo "do_kill?$app&-$sig&$text" > /dev/httpsvc
sleep 2
cat /dev/httpsvcrep
echo "</pre>"

echo "
</center>
<div>
  <div style=\"text-decoration: none; padding-left: 10px; padding-bottom: 10px; border: 0px none 0; vertical-align: bottom; text-align: center; text-decoration: none;\">
  <a href=\"javascript:window.close();\">Close Window</a>
</div>
</body>
</html>"