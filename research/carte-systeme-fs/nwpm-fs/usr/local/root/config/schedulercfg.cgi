#!/bin/sh

if [ "$QUERY_STRING" != "" ]; then
	cmd=${QUERY_STRING%"="*}
	if [ "$cmd" = "var" ]; then
		var=${QUERY_STRING#*"="}
	fi
else
	var=1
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
  <title>Notification Editor</title>
  <style type="text/css">
    ul {list-style-type: none; font-size: 14px; margin: 10px; padding: 0px;}
    li {list-style-type: none; font-size: 14px; margin: 10px; padding: 0px;}
    table {font-size: 14px; font-family: Verdana, Arial, Helvetica, sans-serif;}
    form {border: 1px solid #cccccc; padding-bottom: 10px;}
    select {width: 100px}
  </style>

<script type="text/javascript">

	function fast_select() {
		var action=<%getdb('notifycfg','scheduler_${var}_action')%>
		document.getElementById("action"+action).selected=true;
		
		var timeout=<%getdb('notifycfg','scheduler_${var}_timeout')%>
		document.getElementById("timeout"+timeout).selected=true;
		
		var type=<%getdb('notifycfg','scheduler_${var}_type')%>
		document.getElementById("type"+type).selected=true;
	}

        function gencode(nvar,min,max) {
            for ( var row=min; row<=max; row++) {
                document.write("<option value="+row+" id='var"+nvar+"en"+row+"'>"+row+"</option>");
            }
        }

</script>

</head>

<body style="background-color: #ffffff; margin: 0px; border: 0px" onLoad="fast_select();">

<table style="width: 100%; border: 0px; vertical-align: middle;" cellpadding="0" cellspacing="0">
  <tbody>
    <tr style="background-image: url('/config/img/pw_background_logo.jpg');">
      <td style="width: 435px; height: 112px; text-align: left;"><img style="width: 435px; height: 112px" alt="Logo pCOWeb" src="/config/img/pw_logo.jpg"></td>
      <td style="height: 112px;"><img style="width: 1px; height: 112px;" alt="background" src="/config/img/pw_background_logo.jpg" border="0"></td>
      <td style="width: 182px; height: 112px; text-align: right;"><a href="http://www.carel.com" target="_blank"><img style="width: 182px; height: 112px;" alt="Logo Carel" src="/config/img/pw_logo_carel.jpg" border="0"></a></td>
    </tr>
    <tr style="height: 4px; background-image: url('/config/img/pw_shadow.jpg')">
     <td colspan="3" rowspan="1"><img style="width: 1px; height: 4px" alt="Shadow" src="/config/img/pw_shadow.jpg" border="0"></td>
    </tr>
  </tbody>
</table>

<br>

<div style="margin: 10px; padding: 10px;">

<font style="font-weight: bold; font-size: 16px; text-align: center">Type:</font>
<font style="font-weight: bold; font-size: 18px; color: red">Scheduled </font>
<font style="font-weight: bold; font-size: 16px">Number:</font>
<font style="font-weight: bold; font-size: 18px; color: red">$var</font>

<br><br>

<form id="form1" method="POST" action="schedulercfg.cgi?var=$var">
<ul>
    <li style="padding-top: 10px; border: 0px; margin: 0px; font-weight: bold; color: #000000">Configuration</li>
</ul>

<table style="padding-left: 20px">
    <tr>
        <td style="font-weight: bold; width: 200px;">Main enable</td>
        <td>
           <input type="radio" name="?script:setdb('notifycfg','scheduler_${var}')" value="0" checked="checked">Disabled
           <input type="radio" name="?script:setdb('notifycfg','scheduler_${var}')" value="1" <%checkdbradio('notifycfg','scheduler_${var}','1')%>>Enabled
        </td>
    </tr>
    <tr>
        <td style="font-weight: bold; width: 200px">Timeout:</td>
        <td style="width: 300px">
	<select id=timeout_idx name="?script:setdb('notifycfg','scheduler_${var}_timeout')">
		<option value="10" id="timeout10">10 sec</option>
		<option value="20" id="timeout20">20 sec</option>
		<option value="30" id="timeout30">30 sec</option>
		<option value="60" id="timeout60">1 min</option>
		<option value="120" id="timeout120">2 min</option>
		<option value="180" id="timeout180">3 min</option>
		<option value="300" id="timeout300">5 min</option>
		<option value="600" id="timeout600">10 min</option>
		<option value="1800" id="timeout1800">30 min</option>
		<option value="2400" id="timeout2400">40 min</option>
		<option value="3000" id="timeout3000">50 min</option>
		<option value="3600" id="timeout3600">1 hour</option>
		<option value="7200" id="timeout7200">2 hour</option>
		<option value="10800" id="timeout10800">3 hour</option>
		<option value="14400" id="timeout14400">4 hour</option>
		<option value="18000" id="timeout18000">5 hour</option>
		<option value="21600" id="timeout21600">6 hour</option>
		<option value="25200" id="timeout25200">7 hour</option>
		<option value="28800" id="timeout28800">8 hour</option>
		<option value="32400" id="timeout32400">9 hour</option>
		<option value="36000" id="timeout36000">10 hour</option>
		<option value="72000" id="timeout72000">20 hour</option>
		<option value="108000" id="timeout108000">30 hour</option>
		<option value="144000" id="timeout144000">40 hour</option>
		<option value="180000" id="timeout180000">50 hour</option>
		<option value="216000" id="timeout216000">60 hour</option>
		<option value="252000" id="timeout252000">70 hour</option>
		<option value="288000" id="timeout288000">80 hour</option>
		<option value="324000" id="timeout324000">90 hour</option>
		<option value="360000" id="timeout360000">100 hour</option>
	</select>
	</td>
     </tr>
     <tr>
        <td style="font-weight: bold; width: 200px">Variable type:</td>
        <td style="width: 300px">
		<select name="?script:setdb('notifycfg','scheduler_${var}_type')">
			<option value="0" id="type0">Digital</option>
			<option value="1" id="type1">Analog</option>
			<option value="2" id="type2">Integer</option>
			<!--<option value="3" id="type3">Command</option>-->
		</select>
	</td>
      </tr>
     <tr>
        <td style="font-weight: bold; width: 200px">Variable index:</td>
        <td style="width: 300px">
		<select id='action_idx' name="?script:setdb('notifycfg','scheduler_${var}_action')">
			<script type="text/javascript">
				for (var idx=1; idx<208; idx++) {
					document.write("\t\t<option value=\""+idx+"\" id=\"action"+idx+"\">"+idx+"<\/option>\n")
				}
			</script>
		</select>
	</td>
      </tr>
</table>	

<input type="hidden" name="?script:setdb('notifycfg','scheduler_updated')" value="1" >
<input type="hidden" name="?script:setdb('notifycfg','scheduler_${var}_updated')" value="1" >

<input style="width: 100px; margin-left: 20px; margin-top: 10px" type="submit" value="Submit">
 
</form> 

</div>

<div style="text-decoration: none; padding-left: 10px; padding-bottom: 10px; border: 0px none 0; vertical-align: bottom; text-align: center; text-decoration: none;">
  <a href="javascript:window.close();">Close Window</a>
</div>
</body>
</html>
EOT

} | /usr/local/root/pcotagfilt
