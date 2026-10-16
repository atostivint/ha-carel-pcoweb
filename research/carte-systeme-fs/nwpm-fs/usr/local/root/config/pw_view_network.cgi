#!/bin/bash

cat carel.inc.html

echo "</div><center><table>"
echo "<tr>"
echo "<td rowspan=2>"
echo "<table style='width: 300px; margin-left: 20px; padding: 0px; border: 1px solid gray'>"

for i in vuoto :1 :2 :3 ; do
	
	if [ "$i" = vuoto ]; then
	    interface=eth0
	    i=""
	else
	    interface=eth0$i
	fi

	#echo $i | sed 's/vuoto//g'

	TEMP=`/sbin/ifconfig $interface | grep "inet addr"`

	if [ "$TEMP" = "" ]; then
		break
	fi

	TEMP=`echo $TEMP | sed s/inet.addr://`
	TEMP=`echo $TEMP | sed s/P-t-P.*$//`

	IPV4_ADDR=${TEMP%%" "*}

	TEMP1=${TEMP#*"Bcast:"*}
	BROADCAST=${TEMP1%%" "*}

	NETMASK=${TEMP#*"Mask:"*}

	TEMPDNS=$(cat /etc/resolv.conf | grep nameserver)

	n=0

# Getting information for all the interfaces

echo "
<tr>
    <td colspan=2 style='heigth: 40px; margin: 0px; padding: 0px; border: 0px; text-align: center; background-color: red; color: white; font-weight: bold'>ETH0$i</td>
</tr>
<tr>
    <td style='color:red; font-weigth: bold; font-size: 14px'>IP Address: </td>
    <td style='color: black; font-weight: bold; font-size: 16px; text-align: right'>$IPV4_ADDR</td>
</tr>
<tr>
    <td style='color:red; font-weigth: bold; font-size: 14px'>Netmask: </td>
    <td style='color: black; font-weight: bold; font-size: 16px; text-align: right'>$NETMASK</td>
</tr>
<tr>
    <td style='color:red; font-weigth: bold; font-size: 14px'>Broadcast: </td>
    <td style='color: black; font-weight: bold; font-size: 16px; text-align: right'>$BROADCAST</td>
</tr>
"
done

echo "</table></td>"

#echo "<br>"

# Print DNS servers

for u in $(grep nameserver /etc/resolv.conf | sed 's/nameserver/\ /g'); do 
    declare DNS$n=$u
    n=$((n+1))
done

echo "<td><table style='width: 300px; margin-left: 20px; padding: 0px; border: 1px solid gray'>"
echo "<tr>"
echo "	<td colspan=2 style='text-align: center; background-color: red; color: white; font-weight: bold'>DNS SERVERS</td>"
echo "</tr>"
echo "<tr>"
echo "	<td style='color:red; font-weigth: bold; font-size: 14px'>Primary DNS: </td>"
echo "	<td style='color: black; font-weight: bold; font-size: 16px; text-align: right'>$DNS0</td>"
echo "</tr>"
echo "<tr>"
echo "	<td style='color:red; font-weigth: bold; font-size: 14px'>Secondary DNS: </td>"
echo "	<td style='color: black; font-weight: bold; font-size: 16px; text-align: right'>$DNS1</td>"
echo "</tr>"
echo "</table></td></tr>"

#echo "<br>"

# Print default gateway

e=0
for a in $( /sbin/route -n | grep UG); do
    if [ $e = 1 ]; then
	declare GATEWAY=$a
	break
    else
	e=$((e+1))
    fi
done

echo "
<tr>
    <td>
	<table style='width: 300px; margin-left: 20px; padding: 0px; border: 1px solid gray'>
	    <tr>
		<td colspan=2 style='text-align: center; background-color: red; color: white; font-weight: bold'>GATEWAY</td>
	    </tr>
	    <tr style='width: 250px'>
		<td style='color:red; font-weigth: bold; font-size: 14px'>Default Gateway: </td>
		<td style='color: black; font-weight: bold; font-size: 16px; text-align: right'>$GATEWAY</td>
	    </tr>
	</table>
    </td>
</tr>
</table>

</center>

<br>

<div style='vertical-align: bottom; text-align: center;'><a href='javascript:window.close();'>Close Window</a></div>

</body>
</html>
"