#!/bin/sh

PATH=$PATH:/sbin

#if [ $# -ne 1 ]; then
#    echo "<html><h1>SNMPv3 cmd error.</h1><h2>No command specified!</h2></html>"
#    exit 0
#fi

cat "/usr/local/root/config/carel.inc.html"
echo "
<center>
"

if [ "$1" = "factory" ]; then
	echo "<h1>Restoring SNMPv3 configuration factory defaults:</h1>"
	
	echo "stopping snmpd..<br>"
	echo "stop&snmpd" > /dev/httpsvc
	cat /dev/httpsvcrep > /dev/null 
	
	echo "generating configuration..<br>"
	#rm /usr/local/root/flash/etc/sysconfig/snmpd.conf > /dev/null 2>&1
	#rm /usr/local/root/flash/etc/sysconfig/snmpd.saved > /dev/null 2>&1
	#rm /usr/local/root/flash/etc/sysconfig/snmp > /dev/null 2>&1
	
	echo "rm&/usr/local/root/flash/etc/sysconfig/snmpd.conf" > /dev/httpsvc
	cat /dev/httpsvcrep > /dev/null 
	echo "rm&/usr/local/root/flash/etc/sysconfig/snmpd.saved" > /dev/httpsvc
	cat /dev/httpsvcrep > /dev/null 
	echo "rm&/usr/local/root/flash/etc/sysconfig/snmp" > /dev/httpsvc
	cat /dev/httpsvcrep > /dev/null 
	echo "rm&/usr/local/root/flash/etc/snmpd.conf" > /dev/httpsvc
	cat /dev/httpsvcrep > /dev/null 
	
	echo "usercfg&check_db" > /dev/httpsvc
	cat /dev/httpsvcrep	> /dev/null 2>&1
	echo "usercfg&upd_snmp" > /dev/httpsvc
	cat /dev/httpsvcrep	> /dev/null 2>&1
		
	echo "restarting snmpd..<br>"
	echo "start&snmpd" > /dev/httpsvc
	cat /dev/httpsvcrep > /dev/null 
	
	echo "done<br>"
else
	if [ "$1" = "restore" ]; then
		echo "<h1>Restoring SNMPv3 saved configuration:</h1>"

		echo "stopping snmpd..<br>"
		echo "stop&snmpd" > /dev/httpsvc
		cat /dev/httpsvcrep > /dev/null 

		echo "generating configuration..<br>"
		#rm /usr/local/root/flash/etc/sysconfig/snmpd.conf > /dev/null 2>&1
		#rm /usr/local/root/flash/etc/sysconfig/snmpd.saved > /dev/null 2>&1
		echo "rm&/usr/local/root/flash/etc/sysconfig/snmpd.conf" > /dev/httpsvc
		cat /dev/httpsvcrep > /dev/null 
		echo "rm&/usr/local/root/flash/etc/sysconfig/snmpd.saved" > /dev/httpsvc
		cat /dev/httpsvcrep > /dev/null 

		echo "usercfg&upd_snmp" > /dev/httpsvc
		cat /dev/httpsvcrep	> /dev/null 2>&1

		echo "restarting snmpd..<br>"
		echo "start&snmpd" > /dev/httpsvc
		cat /dev/httpsvcrep > /dev/null 

		echo "done<br>"
	fi
fi
echo "

"


echo "
</div>
  <div style=\"text-decoration: none; padding-left: 10px; padding-bottom: 10px; border: 0px none 0; vertical-align: bottom; text-align: center; text-decoration: none;\">
  <a href=\"javascript:window.close();\">Close Window</a>
</div>
</body>
</html>"
