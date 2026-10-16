#!/bin/sh

cat << EOF
Content-Type: text/html

EOF

cat upload.top.inc.html

if [ "$QUERY_STRING" = "" ]; then
    if [ -f "/tmp/flash.path" ]; then
	read DEVPATH < /tmp/flash.path
	DOFLASH=""
	case "$DEVPATH" in
	    /dev/mtd1)
		echo "FLASH_SYS device selected<br>"
		DOFLASH="$DEVPATH"
		;;
	    /usr/flashdisk/dev/romapps.img)
		echo "FLASH_APPS device selected<br>"
		DOFLASH="$DEVPATH"
		;;
	    /dev/mtd2)
		echo "FLASH_DISK device selected<br>"
		DOFLASH="$DEVPATH"
		;;
	    /dev/mtd0)
		echo "FLASH_ALLDEVICE device selected<br>"
		echo "<b>WARNING: All flash device is about to be erased.<br>"
		echo "User configuration will be destroyed.<br>"
		echo "After reboot, the system will startup in emergency mode,<br>"
		echo "with the default factory network configuration.<br><br>"
		echo "You'll need to upgrade firmware image (flash_apps.bin) after this image.</b><br><br>"
		DOFLASH="$DEVPATH"
		;;
	    *)
		echo "Unknown device '$DEVPATH'.<br>Operation aborted<br>"
		;;
	esac
	
	if [ "$DOFLASH" != "" ]; then
		echo "<br><p>DO NOT RESET OR POWERDOWN THE DEVICE DURING THIS OPERATION!<br>"
	    echo "<pre>"
	
	    echo "upload_and_reboot" > /dev/httpsvc
	
	    cat /dev/httpsvcrep
	    
	#    read ROW < /dev/httpsvcrep
	#    while [ "$ROW" != "" ]; do
	#	echo "$ROW"
	#	read ROW < /dev/httpsvcrep
	#    done
	    
	    echo "</pre>"
	fi
	
    else
	echo "Temporary file with destination device not found.<br>"
	echo "Operation aborted.<br>" 
    fi

else
    rm /tmp/flash.path
    rm /tmp/flash.image
    
    echo "<br>Temporary files removed<br>"
    echo "<br><a href=\"pw_firmware.html\">Go to upload panel</a>"
fi

cat upload.bot.inc.html
