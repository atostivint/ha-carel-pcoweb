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

file=$( echo "<%getdb('ftppush.conf','filename_input')%>" | /usr/local/root/pcotagfilt | tail -n 1 | sed 's/\.xml//' | sed 's/\/usr\/local\/root\/flash\/http\///g' );

if [ "$file" = "" ]; then file="index"; fi

cat pw_choosefile.top.html

cat << EOT

<div id="network-menu" style="padding: 20px">

<ul>
    <li style="padding-top: 10px; border: 0px; margin: 0px; font-weight: bold; color: #000000">Ftp pushed file configuration</li>
</ul>

<div style="margin: 20px">Choose the file you want to push to the ftp server:<br><br>

<form id="form1" method="POST" action="pw_choose_xml_ftpp.cgi" onSubmit="opener.document.getElementById('attachement_ftpp').value=radio_button_checker(); window.close();">
EOT

find /usr/local/root/flash/http/ -maxdepth 1 -type f -name \*.xml -printf "<input type=\"radio\" name=choosedfile id=\"%P\" value=\"%h/%f\">%f<br>\n" 2>/dev/null | sed 's/\.xml//'
#find /usr/local/root/flash/http/ -maxdepth 1 -type f -name \*.xml -printf "<input type=\"radio\" name=name=\"?script:setdb('ftppush.conf','filename_input')\" id=\"%P\" value=\"%h/%f\">%f<br>\n" 2>/dev/null | sed 's/\.xml//'
#find /usr/local/root/flash/http/ -type f -name \*.xml -printf "<input type=\"radio\" name=name=\"?script:setdb('ftppush.conf','filename_input')\" id=\"%P\" value=\"%h/%f\">%P<br>\n" 2>/dev/null | sed 's/\.xml//'

cat  pw_choosefile.bottom.html

} | /usr/local/root/pcotagfilt
