#!/bin/sh

PATH=$PATH:/sbin

if [ $# -ne 1 ]; then
    echo "<html><h1>Error restarting process.</h1><h2>No process specified!</h2></html>"
    exit 0
fi


cat "/usr/local/root/config/carel.inc.html"
echo "
<center>
<h1>Restarting $1 process:</h1>
"

if [ "$1" = "snmpd" ]; then
	#echo "Generating agent configuration file..."
	#/etc/init.d/$1 stop > /dev/null 2>&1
	#/etc/init.d/usercfg upd_snmp > /dev/null 2>&1
	echo "stop&snmpd" > /dev/httpsvc
	cat /dev/httpsvcrep

	echo "usercfg&upd_snmp" > /dev/httpsvc
	cat /dev/httpsvcrep	

	echo "start&snmpd" > /dev/httpsvc
	cat /dev/httpsvcrep
else
	echo "No action specified for $1"
fi

echo "
done
</center>"


echo "
</div>
  <div style=\"text-decoration: none; padding-left: 10px; padding-bottom: 10px; border: 0px none 0; vertical-align: bottom; text-align: center; text-decoration: none;\">
  <a href=\"javascript:window.close();\">Close Window</a>
</div>
</body>
</html>"
