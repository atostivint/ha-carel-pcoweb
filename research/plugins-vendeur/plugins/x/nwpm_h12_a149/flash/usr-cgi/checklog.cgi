#!/bin/bash

cat << EOT
<!DOCTYPE html PUBLIC "-//W3C//DTD HTML 4.01 Transitional//EN">
<html>
<!--tagparser="/pcotagfilt"-->
<head>
  <meta content="text/html; charset=ISO-8859-15" http-equiv="content-type">
  <link rel="stylesheet" href="../http/style/style.css" type="text/css">
  <title>diagnostic</title>
</head>

<body bgcolor='#ffffff' style="margin: 0px; border: 0px; padding: 0px;">

<table style="width: 100%; border: 0px; vertical-align: middle;" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
        <td style="width: 300px; height: 55px; text-align: left;"></td>
        <td style="height: 55px;"></td>
        <td style="width: 400px; height: 55px; text-align: right;"></td>
    </tr>
    <tr>
     <td colspan="3" rowspan="1"></td>
    </TR>
     </tr>
  </tbody>
</table>

<br>

<div style="padding-left: 20px">

<div><font style="font-weight: bold; font-size: 16px">Logger status:  </font><font style="color: #FF0000; font-size: 18px">

EOT

###################################################################

if [ -z "$(/sbin/pidof logger)" ]; then
  echo "Logger isn't running."
else
  if [ -f /tmp/log_status ]; then
    cat /tmp/log_status
  else
    echo "Logger isn't configured or the system clock isn't configured correctly."
  fi
fi

###################################################################

cat << EOT
</font></div>
<div style="padding-top: 20px"><font style="font-weight: bold; font-size: 16px">Free space available:</font>
<pre style="color: #000000">
EOT

###################################################################

df -hP /usr/local/root/flash

cat << EOT

</pre>
</font>
</div>
</div>

<div style="text-decoration: none; padding-left: 10px; padding-bottom: 10px; border: 0px none 0; vertical-align: bottom; text-align: center; text-decoration: none;">
  <a href="javascript:window.close();">Close Window</a>
</div>


</body>
</html>

EOT