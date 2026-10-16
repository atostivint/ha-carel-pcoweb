#!/bin/sh

if [ "$QUERY_STRING" != "" ]; then
        cmd=${QUERY_STRING#%"="*}
	cmd=${cmd%"="*}
	cmd=${cmd%"="*}
	cmd=${cmd%"="*}
	# Usually QUERY_STRING="var_index=10&var_type=Analog&var_value=100.6"
	# after this substitution cmd=var_index
        if [ "$cmd" = "var_index" ]; then
		row=${QUERY_STRING%"&"*}
		row=${row%"&"*}
		row=${row#*"="}
		type=${QUERY_STRING#*"&"*}
		type=${type#*"="}
        fi
else
        row=1
	type=Digital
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
  <title>Carel pCOWeb</title>
</head>
<body bgcolor='#ffffff' style="margin: 0px; border: 0px; padding: 0px;">
<table style="width: 100%; border: 0px; vertical-align: middle;" cellpadding="0" cellspacing="0">
  <tbody>
    <tr style="background-image: url('/config/img/pw_background_logo.jpg');">
      <td style="width: 435px; height: 112px; text-align: left;"><img style="width: 435px; height: 112px" alt="Logo pCOWeb" src="/config/img/pw_logo.jpg"></td>
      <td style="height: 112px;"></td>
    </tr>
    <tr style="height: 4px; background-image: url('/config/img/pw_shadow.jpg')">
     <td colspan="2" rowspan="1"><img style="width: 1px; height: 4px" alt="Shadow" src="/config/img/pw_shadow.jpg" border="0"></td>
    </tr>
  </tbody>
</table>

<div style="padding-left: 20px"> <!-- Closed ad the end of the page -->

<div style="padding: 10px; border: 0px; margin: 0px; font-weight: bold; color: #000000">Read variable from pCOx</div>

<form style="padding: 20px; padding-top: 0px" method="GET" action="pw_demo.cgi">

<div style="padding-bottom: 10px; font-size: 14px">Choose the variable</div>

<div style="padding: 20px; display: inline"><select name="var_index">

<script type="text/javascript">
    for ( var row=1; row<=207; row++) { 
	if ( row != "$row")
	    document.write("<option value='"+row+"'>"+row+"<\/option>");
	else
	    document.write("<option value=\""+row+"\" selected>"+row+"<\/option>");
    }
</script>


EOT

#var=1
#while let "var < 208"; do
#        echo -n "		<option value=\"${var}\" "
#        if [ $var = $row ]; then
#                echo -n "selected"
#        fi
#        echo ">${var}</option>"
#        let "var=var+1"
#done

echo "
	</select>
	</div>
	<div style='display: inline;'><select name='var_type'>"

count=1
for flag in Digital Analog Integer; do
    echo -n "	<option value=\"$flag\" "
    if [ $type = $flag ]; then
        echo -n "selected"
        flag_count=$count
    fi
    echo ">${flag}</option>"
    let "count=count+1"
done

if [ $type = "Integer" ]; then
    min_limit="-32768";
    max_limit="32767";
fi

if [ $type = "Digital" ]; then
    min_limit="0";
    max_limit="1";
fi

if [ $type = "Analog" ]; then
    min_limit="-3276.8";
    max_limit="3276.7";
fi

cat << __EOT__
        </select>
    </div>
    <div style="padding: 10px; display: inline"><input style="width: 100px; margin-left: 20px" type="submit" value="Read"></div>
    <br><br>
    <div style="padding: 10px; padding-bottom: 0px; display: inline">Current value:</div>
    <div style="display: inline; color: green; font-weight: bold"> <%var(0,$flag_count,$row)%></div>
</form>

<div style="padding: 10px; border: 0px; margin: 0px; font-weight: bold; color: #000000">Write variable to pCOx</div>

<!--<div style="padding: 10px;  font-size: 14px">Write the new values</div>-->

<form method="POST" action="">
    <div style="display: inline; padding: 20px; font-size: 14px">Variable $type $row new value:</div>
    <div style="display: inline; padding: 10px">
	<input style="width: 80px" type="text" name="?script:var(0,$flag_count,$row,$min_limit,$max_limit)" value="<%var(0,$flag_count,$row)%>">
    </div>
    <div style="display: inline">
	<input style="width: 100px; margin-left: 20px" type="submit" value="Write">
    </div>
</form>    

<div style="padding-top: 20px; padding-left: 10px">Operation result: <div style="padding-top: 10px; display: inline; font-weight: bold; color: <%setres('gray">Undefined','green">Ok','red">Timeout')%></div></div>
</div>


<div style="padding: 30px; padding-top: 20px; padding-bottom: 0px; font-weight: bold">Operation result legend:</div>
<div style="padding-left: 10px">
<ul>
    <li style="color: gray">Undefined<div style="display: inline; color: gray"> : Last action issued didn't need any pCOx answer</div></li>
    <li style="color: green">Ok<div style="display: inline; color: gray"> : pCOx sent back a value</div></li>
    <li style="color: red">Timeout<div style="display: inline; color: gray"> : pCOx didn't send back any value</div></li>
</ul>
</div>

<div style="text-decoration: none; padding-left: 10px; padding-bottom: 10px; padding-top: 20px; border: 0px none 0; vertical-align: bottom; text-align: center; text-decoration: none;">
  <a href="javascript:window.close();">Close Window</a>
</div>
</body>
</html>

__EOT__
} | /usr/local/root/pcotagfilt
