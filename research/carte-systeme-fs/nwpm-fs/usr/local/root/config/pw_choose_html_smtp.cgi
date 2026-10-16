#!/bin/bash

if [ "$QUERY_STRING" != "" ]; then
        tmp=${QUERY_STRING%"&"*}
        cmd=${tmp%"="*}
        echo "cmd = '$cmd'"
        if [ "$cmd" = "type" ]; then
                type=${tmp#*"="}
        fi

        tmp=${QUERY_STRING#*"&"}
        cmd=${tmp%"="*}
        echo "cmd = '$cmd'"
        if [ "$cmd" = "var" ]; then
                row=${tmp#*"="}
        fi
else
        type=0
        row=1
fi

echo $type
echo $row

if [ "$REQUEST_METHOD" = "POST" ]; then
        read QUERY_STRING
        REQUEST_METHOD=GET
        export REQUEST_METHOD
        export QUERY_STRING
fi

{

file=$( echo "<%getdb('ssmtp.conf','email${type}${row}_body_file')%>" | /usr/local/root/pcotagfilt | tail -n 1 | sed 's/\.html//' | sed 's/\/http\///g' );

if [ "$file" = "" ]; then file="index"; fi

cat pw_choosefile.top.html

cat << EOT

<div id="network-menu" style="padding: 20px">

<ul>
    <li style="padding-top: 10px; border: 0px; margin: 0px; font-weight: bold; color: #000000">Email body file configuration</li>
</ul>

<div style="margin: 20px">Choose the file you want to use as body in your email messages:<br><br>


<form id="form1" method="POST" action="pw_choose_html_smtp.cgi?type=${type}&var=${row}" onSubmit="opener.document.getElementById('BodyFromFile').value=radio_button_checker(); window.close();">
EOT

find /usr/local/root/flash/http/ -maxdepth 1 -type f -name \*.html -printf "<input type=\"radio\" name=choosedfile id=\"%P\" value=\"/http/%f\">%f<br>\n" 2>/dev/null | sed 's/\.html//'
#find /usr/local/root/flash/http/ -maxdepth 1 -type f -name \*.html -printf "<input type=\"radio\" name=name=\"?script:setdb('ssmtp.conf','email${type}${row}_body_file')\" id=\"%P\" value=\"/http/%f\">%f<br>\n" 2>/dev/null | sed 's/\.html//'
#find /usr/local/root/flash/http/ -type f -name \*.html -printf "<input type=\"radio\" name=name=\"?script:setdb('ssmtp.conf','email${type}${row}_body_file')\" id=\"%P\" value=\"/http/%f\">%P<br>\n" 2>/dev/null | sed 's/\.html//'

cat  pw_choosefile.bottom.html

} | /usr/local/root/pcotagfilt
