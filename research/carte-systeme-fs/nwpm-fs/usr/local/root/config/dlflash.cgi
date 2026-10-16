#!/bin/sh

PATH="$PATH:/usr/local/sbin"

if [ "$QUERY_STRING" = "" ]; then
    cat << EOF
Content-Type: text/html

EOF
    cat carel.inc.html
    cat << EOF
<br>
Press the button to start flash downloading.
<form>
<!--Select image to backup:&nbsp;<select name="flash">
<option value="disk">Flash Disk
<option value="apps">ROM Apps
<option value="sys">System
</select>-->
<input type="hidden" name="flash" value="disk">
<input type="submit" value="Backup Flash Disk">
</form>
<br>
<div style="text-decoration: none; padding-left: 10px; padding-bottom: 10px; border: 0px none 0; vertical-align: bottom; text-align: center; text-decoration: none;">
  <a href="javascript:window.close();">Close Window</a>
</div>
</body>
</html>
EOF

else

    FLASH=${QUERY_STRING%"="*}
    if [ "$FLASH" = "flash" ]; then
	WICH=${QUERY_STRING##*"="}
	if [ "$WICH" = "disk" ]; then
	    cat << EOF
Content-Type: application/octet-stream
Content-Disposition: attachment; filename=flash-disk.bin

EOF
	    echo "umount_blkflash" >/dev/httpsvc
	    str2image -t 2 -f /dev/mtd3
	    echo "mount_blkflash" >/dev/httpsvc
	fi
	
	if [ "$WICH" = "apps" ]; then
	    cat << EOF
Content-Type: application/octet-stream
Content-Disposition: attachment; filename=flash-apps.bin

EOF
	    str2image -t 1 -f /usr/flashdisk/dev/romapps.img 
	    
	fi
	
	if [ "$WICH" = "sys" ]; then
	    cat << EOF
Content-Type: application/octect-stream
Content-Disposition: attachment; filename=flash-sys.bin

EOF
	    str2image -t 0 -f /dev/mtd1
	fi
    fi
fi
