#!/bin/sh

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

if [ "$REQUEST_METHOD" = "POST" ]; then
	read QUERY_STRING
	REQUEST_METHOD=GET
	export REQUEST_METHOD
	export QUERY_STRING
fi

{

cat << EOT
<!DOCTYPE html PUBLIC "-//W3C//DTD HTML 4.01 Transitional//EN">
<html>
<!--tagparser="/pcotagfilt"-->
<head>
  <meta content="text/html; charset=ISO-8859-15" http-equiv="content-type">
  <link rel="stylesheet" href="/config/style.css" type="text/css">
  <title>Traps Editor</title>
</head>

<body bgcolor='#ffffff' style="margin: 0px; border: 0px; padding: 0px;">

<table style="width: 100%; border: 0px; vertical-align: middle;" cellpadding="0" cellspacing="0">
  <tbody>
    <tr style="background-image: url('/config/img/pw_background_logo.jpg');">
      <td style="width: 435px; height: 112px"><img style="width: 435px; height: 112px" alt="Logo pCOWeb" src="/config/img/pw_logo.jpg"></td>
      <td style="color: #FFFFFF; vertical-align: bottom; text-align: right; margin-rigth: 20px; padding-rigth: 30px; font-size: 30px; font-weigth: bold; height: 112px;">Traps Editor</td>
    </tr>
    <tr style="height: 4px; background-image: url('/config/img/pw_shadow.jpg')">
     <td colspan="2" rowspan="1"><img style="width: 1px; height: 4px" alt="Shadow" src="/config/img/pw_shadow.jpg" border="0"></td>
    </tr>
  </tbody>
</table>

<br>
<form style="padding-left: 10px" name="form2" method="GET" action="">
Type: <select name="type">

EOT
	
###################################################################

echo  -n "<option value =\"0\" "
	if [ "0" = "$type" ]; then
		echo -n "selected"
	fi
echo ">Digital </option>"

echo  -n "<option value =\"1\" "
	if [ "1" = "$type" ]; then
		echo -n "selected"
	fi
echo ">Analog </option>"

echo  -n "<option value =\"2\" "
	if [ "2" = "$type" ]; then
		echo -n "selected"
	fi
echo ">Integer </option>"


###################################################################

cat << EOT
</select>
Variable: <select name="var">
EOT
	
###################################################################

var=1
while let "var < 200"; do
	echo -n "<option value=\"${var}\" "
	if [ $var = $row ]; then
		echo -n "selected"
	fi
	echo -n ">${var}</option>"
	let "var=var+1"
done

###################################################################

cat << EOT
</select>
<input type="submit" value="SELECT">
<hr>
</form>
<br>
<center>
<form method="POST">
<table style="width: 800px; text-align: center; table-layout: fixed; border: 1px solid #cccccc; font-size: 12px;" border="1" cellspacing="0" cellpadding="2">
<tbody style="font-size: 12px">
<tr style="font-weigth: bold">
  <td style="width: 30px">-</td>
  <td style="width: 100px">Version</td>
  <td style="width: 160px">EnterpriseOID</td>
  <td style="width: 100px">Retry</td>
  <td style="width: 100px">Timeout</td>
  <td style="width: 160px">Var OID</td>
  <td style="width: 100px">Hosts</td>
</tr>
EOT


###################################################################

let "row_limit=row+1"
while let "row < row_limit"; do
cat << EOT
<tr style="font-size: 12px;">
  <td>$row:</td>
  <td>
    <select name="?script:setdb('snmptrap','trap${type}${row}_version')">
      <option value="1" <%checkdbsel('snmptrap','trap${type}${row}_version','1')%>>TrapV1</option>
      <option value="2" <%checkdbsel('snmptrap','trap${type}${row}_version','2')%>>Inform (v2c)</option>
      <option value="3" <%checkdbsel('snmptrap','trap${type}${row}_version','3')%>>Inform (v3)</option>
    </select>
  </td>
  <td>
		<input type="text" name="?script:setdb('snmptrap','trap${type}${row}_enterpriseOID')" 
			value="<%getdb('snmptrap','trap${type}${row}_enterpriseOID')%>"></td>
	</td>
  <td>
    <select name="?script:setdb('snmptrap','trap${type}${row}_retry')">
      <option value="0" <%checkdbsel('snmptrap','trap${type}${row}_retry','0'%>>NO</option>
      <option value="1" <%checkdbsel('snmptrap','trap${type}${row}_retry','1'%>>1</option>
      <option value="2" <%checkdbsel('snmptrap','trap${type}${row}_retry','2'%>>2</option>
      <option value="3" <%checkdbsel('snmptrap','trap${type}${row}_retry','3'%>>3</option>
      <option value="4" <%checkdbsel('snmptrap','trap${type}${row}_retry','4'%>>4</option>
      <option value="5" <%checkdbsel('snmptrap','trap${type}${row}_retry','5'%>>5</option>
      <option value="6" <%checkdbsel('snmptrap','trap${type}${row}_retry','6'%>>6</option>
      <option value="7" <%checkdbsel('snmptrap','trap${type}${row}_retry','7'%>>7</option>
      <option value="8" <%checkdbsel('snmptrap','trap${type}${row}_retry','8'%>>8</option>
      <option value="9" <%checkdbsel('snmptrap','trap${type}${row}_retry','9'%>>9</option>
      <option value="10" <%checkdbsel('snmptrap','trap${type}${row}_retry','10'%>>10</option>
    </select>
  </td>  
  <td>
    <select name="?script:setdb('snmptrap','trap${type}${row}_timeout')">
      <option value="1" <%checkdbsel('snmptrap','trap${type}${row}_timeout','1')%>>1 sec</option>
      <option value="2" <%checkdbsel('snmptrap','trap${type}${row}_timeout','2')%>>2 sec</option>
      <option value="5" <%checkdbsel('snmptrap','trap${type}${row}_timeout','5')%>>5 sec</option>
      <option value="10" <%checkdbsel('snmptrap','trap${type}${row}_timeout','10')%>>10 sec</option>
      <option value="20" <%checkdbsel('snmptrap','trap${type}${row}_timeout','20')%>>20 sec</option>
      <option value="30" <%checkdbsel('snmptrap','trap${type}${row}_timeout','30')%>>30 sec</option>
      <option value="60" <%checkdbsel('snmptrap','trap${type}${row}_timeout','60')%>>1 min</option>
      <option value="120" <%checkdbsel('snmptrap','trap${type}${row}_timeout','120')%>>2 min</option>
      <option  value="180" <%checkdbsel('snmptrap','trap${type}${row}_timeout','180')%>>3 min</option>
      <option value="300" <%checkdbsel('snmptrap','trap${type}${row}_timeout','300')%>>5 min</option>
      <option value="600" <%checkdbsel('snmptrap','trap${type}${row}_timeout','600')%>>10 min</option>
      <option value="1800" <%checkdbsel('snmptrap','trap${type}${row}_timeout','1800')%>>30 min</option>
    </select>
  </td>
  <td>
    <center>
    <table>
      <tr>
        <td><input type="test" name="?script:setdb('snmptrap','trap${type}${row}_varoid1')" value="<%getdb('snmptrap','trap${type}${row}_varoid1')%>"></td>
      </tr>
      <tr>
        <td><input type="text" name="?script:setdb('snmptrap','trap${type}${row}_varoid2')" value="<%getdb('snmptrap','trap${type}${row}_varoid2')%>"></td>
      </tr>
      <tr>
        <td><input type="text" name="?script:setdb('snmptrap','trap${type}${row}_varoid3')" value="<%getdb('snmptrap','trap${type}${row}_varoid3')%>"></td>
      </tr>
      <tr>
        <td><input type="text" name="?script:setdb('snmptrap','trap${type}${row}_varoid4')" value="<%getdb('snmptrap','trap${type}${row}_varoid4')%>"></td>
      </tr>
      <tr>
        <td><input type="text" name="?script:setdb('snmptrap','trap${type}${row}_varoid5')" value="<%getdb('snmptrap','trap${type}${row}_varoid5')%>"></td>
      </tr>
    </table>
    </center>
  </td>

  <td>
    <center>
    <table>
      <tr>
        <td><input type="test" name="?script:setdb('snmptrap','trap${type}${row}_host1')" value="<%getdb('snmptrap','trap${type}${row}_host1')%>" size="4"></td>
        <td style="font-size: 12px;"><a href="/config/hostcfg.cgi?host=<%getdb('snmptrap','trap${type}${row}_host1')%>" target="HostEditor" onclick="window.open('/config/hostcfg.cgi?host=<%getdb('snmptrap','trap${type}${row}_host1')%>,'HostEditor','height=500, width=900,toolbar=no,status=no,menubar=no,scrollbars=no,resizable=no'); return false;" id="valore0">Edit</a>
      </tr>
      <tr>
        <td><input type="text" name="?script:setdb('snmptrap','trap${type}${row}_host2')" value="<%getdb('snmptrap','trap${type}${row}_host2')%>" size="4"></td>
        <td style="font-size: 12px;"><a href="/config/hostcfg.cgi?host=<%getdb('snmptrap','trap${type}${row}_host2')%>" target="HostEditor" onclick="window.open('/config/hostcfg.cgi?host=<%getdb('snmptrap','trap${type}${row}_host2')%>,'HostEditor','height=500, width=900,toolbar=no,status=no,menubar=no,scrollbars=no,resizable=no'); return false;" id="valore0">Edit</a>
      </tr>
      <tr>
        <td><input type="text" name="?script:setdb('snmptrap','trap${type}${row}_host3')" value="<%getdb('snmptrap','trap${type}${row}_host3')%>" size="4"></td>
        <td style="font-size: 12px;"><a href="/config/hostcfg.cgi?host=<%getdb('snmptrap','trap${type}${row}_host3')%>" target="HostEditor" onclick="window.open('/config/hostcfg.cgi?host=<%getdb('snmptrap','trap${type}${row}_host3')%>,'HostEditor','height=500, width=900,toolbar=no,status=no,menubar=no,scrollbars=no,resizable=no'); return false;" id="valore0">Edit</a>
      </tr>
      <tr>
        <td><input type="text" name="?script:setdb('snmptrap','trap${type}${row}_host4')" value="<%getdb('snmptrap','trap${type}${row}_host4')%>" size="4"></td>
        <td style="font-size: 12px;"><a href="/config/hostcfg.cgi?host=<%getdb('snmptrap','trap${type}${row}_host4')%>" target="HostEditor" onclick="window.open('/config/hostcfg.cgi?host=<%getdb('snmptrap','trap${type}${row}_host4')%>,'HostEditor','height=500, width=900,toolbar=no,status=no,menubar=no,scrollbars=no,resizable=no'); return false;" id="valore0">Edit</a>
      </tr>
      <tr>
        <td><input type="text" name="?script:setdb('snmptrap','trap${type}${row}_host5')" value="<%getdb('snmptrap','trap${type}${row}_host5')%>" size="4"></td>
        <td style="font-size: 12px;"><a href="/config/hostcfg.cgi?host=<%getdb('snmptrap','trap${type}${row}_host5')%>" target="HostEditor" onclick="window.open('/config/hostcfg.cgi?host=<%getdb('snmptrap','trap${type}${row}_host5')%>,'HostEditor','height=500, width=900,toolbar=no,status=no,menubar=no,scrollbars=no,resizable=no'); return false;" id="valore0">Edit</a>
      </tr>
    </table>
    </center>
  </td>
</tr>

<input type="hidden" name="?script:setdb('notifycfg','handler_type_1')" value="trap">
EOT
	let "row=row+1"
done


###################################################################

cat << EOT
</tbody>
</table>
</center>
<br>
<input style="width: 100px; margin-left: 20px; margin-top: 10px" type="submit" value="Submit">
</form>
<div style="text-decoration: none; padding-left: 10px; padding-bottom: 10px; border: 0px none 0; vertical-align: bottom; text-align: center; text-decoration: none;">
  <a href="javascript:window.close();">Close Window</a>
</div>
</body>
</html>
EOT

} | /usr/local/root/pcotagfilt
