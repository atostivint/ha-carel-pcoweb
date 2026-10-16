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
cat /tmp/winload_view 2>/dev/null

unlock_winload

while [ -e /tmp/winload_running ]; do

	sleep 1
	lock_winload

	mv -f /tmp/winload /tmp/winload_old 2>/dev/null
	cat /tmp/winload_old >> /tmp/winload_view 2>/dev/null
	touch /tmp/winload 2>/dev/null
	chmod 777 /tmp/winload 2>/dev/null
	cat /tmp/winload_old 2>/dev/null
	rm -f /tmp/winload_old

	unlock_winload
done

cat /usr/local/root/config/carel.bottom.html 2>/dev/null
rm -f /tmp/winload /tmp/winload_old
