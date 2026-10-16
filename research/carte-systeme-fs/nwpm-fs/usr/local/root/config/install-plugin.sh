#!/bin/sh

source /etc/profile > /dev/null 2>&1 

PLUGINNAME=`cat pluginname`
PLUGINS="/usr/local/root/flash/http/plugins"
UNINSTALL="$CONF_USERS/uninstall-$PLUGINNAME.sh"

echo -n "

#!/bin/bash

source /etc/profile > /dev/null 2>&1

for a in " > $UNINSTALL

for i in `ls bin_users`; do
    if [ ! -f $BIN_USERS/$i ]; then
	cp bin_users/$i $BIN_USERS > /dev/null 2>&1
	if [ "$?" = "0" ]; then
	    result="color: green\">[ok]"
        else
	    result="color: red\">[!!!]"
        fi
    else
	result="color: red\">[Yet present]"
    fi
    echo " - User \"$i\" binary install <div style=\"display: inline; $result</div><br>"
    chmod +x $BIN_USERS/$i > /dev/null 2>&1
    echo -n "$BIN_USERS/$i " >> $UNINSTALL
done

for i in `ls conf_users`; do
    if [ ! -f $CONF_USERS/$i ]; then
        cp conf_users/$i $CONF_USERS > /dev/null 2>&1
        if [ "$?" = "0" ]; then
	    result="color: green\">[ok]"
        else
	    result="color: red\">[!!!]"
        fi
    else
	result="color: red\">[Yet present]"
    fi
    echo " - User \"$i\" configurations install <div style=\"display: inline; $result</div><br>"
    echo -n "$CONF_USERS/$i " >> $UNINSTALL
done

for i in `ls plugins`; do
    if [ ! -f $PLUGINS/$i ]; then
        cp plugins/$i $PLUGINS > /dev/null 2>&1
        if [ "$?" = "0" ]; then
	    result="color: green\">[ok]"
        else
	    result="color: red\">[!!!]"
        fi
    else
	result="color: red\">[Yet present]"
    fi
    echo " - User \"$i\" html plugins pages <div style=\"display: inline; $result</div><br>"
    chmod 644 $PLUGINS/$i
    echo -n "$PLUGINS/$i " >> $UNINSTALL
done

for i in `ls rc_users`; do
    if [ ! -f $RC_USERS/$i ]; then
        cp rc_users/$i $RC_USERS > /dev/null 2>&1
	if [ "$?" = "0" ]; then
	    result="color: green\">[ok]"
	else
	    result="color: red\">[!!!]"
        fi
    else
	result="color: red\">[Yet present]"
    fi
    echo " - User \"$i\" plugin scripts <div style=\"display: inline; $result</div><br>"
    chmod +x $RC_USERS/$i > /dev/null 2>&1
    echo -n "$RC_USERS/$i " >> $UNINSTALL
done

echo "; do
    rm \$a > /dev/null 2>&1
    if [ \"\$?\" = \"0\" ]; then
	result=\"color: green\\\">[ok]\"
    else
	result=\"color: red\\\">[!!!]\"
    fi
    echo \" - \$a uninstall report <div style=\\\"display: inline; \$result</div><br>\"
done " >> $UNINSTALL
