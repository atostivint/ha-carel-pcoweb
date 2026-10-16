#!/bin/bash

function lock_winload () {
    while [ -e /tmp/winload_lock ]; do
        sleep 1
    done
    touch /tmp/winload_lock 2>/dev/null
}

function unlock_winload () {
    rm -f /tmp/winload_lock
}

cat /usr/local/root/config/pcoload.top.html 2>/dev/null

if [ ! -e /tmp/winload_running ]; then
	#Protected for double press
	echo do_winload > /dev/httpsvc
	sleep 1
else
	cat /tmp/winload_view 2>/dev/null
fi

# Potrebbe essere eliminato usando ajax
while [ -e /tmp/winload_running ]; do

	lock_winload

	mv -f /tmp/winload /tmp/winload_old 2>/dev/null
	cat /tmp/winload_old >> /tmp/winload_view
	touch /tmp/winload 2>/dev/null
	chmod 777 /tmp/winload 2>/dev/null
	cat /tmp/winload_old 2>/dev/null
	rm -f /tmp/winload_old

	unlock_winload
	sleep 1
done

cat /usr/local/root/config/carel.bottom.html 2>/dev/null
rm -f /tmp/winload /tmp/winload_old
