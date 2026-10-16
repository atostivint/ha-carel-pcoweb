#!/bin/bash

cat << EOT
<!DOCTYPE html PUBLIC "-//W3C//DTD HTML 4.01 Transitional//EN">
<html>
<!--tagparser="/pcotagfilt"-->
<head>
  <meta content="text/html; charset=ISO-8859-15" http-equiv="content-type">
  <link rel="stylesheet" href="style.css" type="text/css">
  <title>Traps Editor</title>
</head>

<body bgcolor='#ffffff' style="margin: 0px; border: 0px; padding: 0px;">

<table style="width: 100%; border: 0px; vertical-align: middle;" cellpadding="0" cellspacing="0">
  <tbody>
    <tr style="background-image: url('img/pw_background_logo.jpg');">
      <td style="width: 435px; height: 112px"><img style="width: 435px; height: 112px" alt="Logo pCOWeb" src="img/pw_logo.jpg"></td>
      <td style="color: #FFFFFF; vertical-align: bottom; text-align: right; margin-rigth: 20px; padding-rigth: 30px; font-size: 30px; font-weigth: bold; height: 112px;"> </td>
    </tr>
    <tr style="height: 4px; background-image: url('img/pw_shadow.jpg')">
     <td colspan="2" rowspan="1"><img style="width: 1px; height: 4px" alt="Shadow" src="img/pw_shadow.jpg" border="0"></td>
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

<div style="text-decoration: none; vertical-align: bottom; text-align: center">
  <a href="javascript:window.close();">Close Window</a>
</div>


</body>
</html>

EOT
