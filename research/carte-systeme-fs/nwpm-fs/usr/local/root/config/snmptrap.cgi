#!/bin/sh

if [ "$QUERY_STRING" != "" ]; then
	cmd=${QUERY_STRING%"="*}
	if [ "$cmd" = "var" ]; then
		row=${QUERY_STRING#*"="}
	fi
else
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
  <td style="width: 70px">Enabled</td>
  <td style="width: 100px">Trigger</td>
  <td style="width: 100px">Destination</td>
  <td style="width: 160px">Trap OID</td>
  <td style="width: 90px">Acknowledge</td>
  <td style="width: 85px">Ack interval</td>
  <td style="width: 165px">Vars OID</td>
</tr>
EOT

###################################################################

let "row_limit=row+1"
while let "row < row_limit"; do
cat << EOT
<tr style="font-size: 12px;">
  <td>$row:</td>
  <td>
    <select name="?script:setdb('snmptrap','r${row}_enabled')">
      <option value="0" <%checkdbsel('snmptrap','r${row}_enabled','0')%>>NO</option>
      <option value="1" <%checkdbsel('snmptrap','r${row}_enabled','1')%>>YES</option>
    </select>
  </td>
  <td>
    <select name="?script:setdb('snmptrap','r${row}_trigger')">
      <option value="1" <%checkdbsel('snmptrap','r${row}_trigger','1')%>>Positive</option>
      <option value="-1" <%checkdbsel('snmptrap','r${row}_trigger','-1')%>>Negative</option>
      <option value="0" <%checkdbsel('snmptrap','r${row}_trigger','0')%>>Pos & Neg</option>
    </select>
  </td>
  <td>
    <table style="font-size: 12px;">
      <tr>
        <td style="font-weigth: bold">Host1</td>
        <td>
          <select name="?script:setdb('snmptrap','r${row}_dest1')">
            <option value="0" <%checkdbsel('snmptrap','r${row}_dest1','0')%>>NO</option>
            <option value="1" <%checkdbsel('snmptrap','r${row}_dest1','1')%>>YES</option>
          </select>
        </td>
      </tr>
      <tr>
        <td style="font-weigth: bold">Host2</td>
        <td>
          <select name="?script:setdb('snmptrap','r${row}_dest2')">
            <option value="0" <%checkdbsel('snmptrap','r${row}_dest2','0')%>>NO</option>
            <option value="1" <%checkdbsel('snmptrap','r${row}_dest2','1')%>>YES</option>
          </select>
        </td>
      </tr>
      <tr>
        <td style="font-weigth: bold">Host3</td>
        <td>
          <select name="?script:setdb('snmptrap','r${row}_dest3')">
            <option value="0" <%checkdbsel('snmptrap','r${row}_dest3','0')%>>NO</option>
            <option value="1" <%checkdbsel('snmptrap','r${row}_dest3','1')%>>YES</option>
          </select>
        </td>
      </tr>
      <tr>
        <td style="font-weigth: bold">Host4</td>
        <td>
          <select name="?script:setdb('snmptrap','r${row}_dest4')">
            <option value="0" <%checkdbsel('snmptrap','r${row}_dest4','0')%>>NO</option>
            <option value="1" <%checkdbsel('snmptrap','r${row}_dest4','1')%>>YES</option>
          </select>
        </td>
      </tr>
    </table>
  </td>
  <td><input type="text" name="?script:setdb('snmptrap','r${row}_trapoid')" value="<%getdb('snmptrap','r${row}_trapoid')%>"></td>
  <td>
    <select name="?script:setdb('snmptrap','r${row}_ack')">
      <option value="0" <%checkdbsel('snmptrap','r${row}_ack','0'%>>NO</option>
      <option value="1" <%checkdbsel('snmptrap','r${row}_ack','1'%>>1</option>
      <option value="2" <%checkdbsel('snmptrap','r${row}_ack','2'%>>2</option>
      <option value="5" <%checkdbsel('snmptrap','r${row}_ack','5'%>>5</option>
      <option value="10" <%checkdbsel('snmptrap','r${row}_ack','10'%>>10</option>
      <option value="20" <%checkdbsel('snmptrap','r${row}_ack','20'%>>20</option>
      <option value="30" <%checkdbsel('snmptrap','r${row}_ack','30'%>>30</option>
      <option value="50" <%checkdbsel('snmptrap','r${row}_ack','50'%>>50</option>
      <option value="70" <%checkdbsel('snmptrap','r${row}_ack','70'%>>70</option>
      <option value="100" <%checkdbsel('snmptrap','r${row}_ack','100'%>>100</option>
      <option value="200" <%checkdbsel('snmptrap','r${row}_ack','200'%>>200</option>
      <option value="500" <%checkdbsel('snmptrap','r${row}_ack','500'%>>500</option>
      <option value="1000" <%checkdbsel('snmptrap','r${row}_ack','1000'%>>1000</option>
      <option value="2000" <%checkdbsel('snmptrap','r${row}_ack','2000'%>>2000</option>
      <option value="5000" <%checkdbsel('snmptrap','r${row}_ack','5000'%>>5000</option>
      <option value="10000" <%checkdbsel('snmptrap','r${row}_ack','10000'%>>10000</option>
      <option value="20000" <%checkdbsel('snmptrap','r${row}_ack','20000'%>>20000</option>
    </select>
  </td>
  <td>
    <select name="?script:setdb('snmptrap','r${row}_time')">
      <option value="1" <%checkdbsel('snmptrap','r${row}_time','1')%>>1 sec</option>
      <option value="2" <%checkdbsel('snmptrap','r${row}_time','2')%>>2 sec</option>
      <option value="5" <%checkdbsel('snmptrap','r${row}_time','5')%>>5 sec</option>
      <option value="10" <%checkdbsel('snmptrap','r${row}_time','10')%>>10 sec</option>
      <option value="20" <%checkdbsel('snmptrap','r${row}_time','20')%>>20 sec</option>
      <option value="30" <%checkdbsel('snmptrap','r${row}_time','30')%>>30 sec</option>
      <option value="60" <%checkdbsel('snmptrap','r${row}_time','60')%>>1 min</option>
      <option value="120" <%checkdbsel('snmptrap','r${row}_time','120')%>>2 min</option>
      <option  value="180" <%checkdbsel('snmptrap','r${row}_time','180')%>>3 min</option>
      <option value="300" <%checkdbsel('snmptrap','r${row}_time','300')%>>5 min</option>
      <option value="600" <%checkdbsel('snmptrap','r${row}_time','600')%>>10 min</option>
      <option value="1800" <%checkdbsel('snmptrap','r${row}_time','1800')%>>30 min</option>
    </select>
  </td>
  <td>
    <center>
    <table>
      <tr>
        <td><input type="test" name="?script:setdb('snmptrap','r${row}_valoid1')" value="<%getdb('snmptrap','r${row}_valoid1')%>"></td>
      </tr>
      <tr>
        <td><input type="text" name="?script:setdb('snmptrap','r${row}_valoid2')" value="<%getdb('snmptrap','r${row}_valoid2')%>"></td
      </tr>
      <tr>
        <td><input type="text" name="?script:setdb('snmptrap','r${row}_valoid3')" value="<%getdb('snmptrap','r${row}_valoid3')%>"></td
      </tr>
      <tr>
        <td><input type="text" name="?script:setdb('snmptrap','r${row}_valoid4')" value="<%getdb('snmptrap','r${row}_valoid4')%>"></td
      </tr>
      <tr>
        <td><input type="text" name="?script:setdb('snmptrap','r${row}_valoid5')" value="<%getdb('snmptrap','r${row}_valoid5')%>"></td
      </tr>
    </table>
    </center>
  </td>
</tr>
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
