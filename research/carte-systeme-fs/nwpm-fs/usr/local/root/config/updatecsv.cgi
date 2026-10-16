#!/bin/bash

if [ "$QUERY_STRING" = "done=Yes" ]; then
	updated="1"
fi

cat << EOF

<!DOCTYPE html PUBLIC "-//W3C//DTD HTML 4.01 Transitional//EN">
<html>
<!--tagparser="/pcotagfilt"-->
<head>
  <meta content="text/html; charset=ISO-8859-15" http-equiv="content-type">
  <meta http-equiv="refresh" content="30;url=updatecsv.cgi?done=Yes">
  <LINK rel="stylesheet" href="style.css" type="text/css">
<title>pCOWeb Configuration</title>
</head>
<body bgcolor='#ffffff' style="margin: 0px; border: 0px; padding: 0px;">
<table style="width: 100%; border: 0px; vertical-align: middle;" cellpadding="0" cellspacing="0">
  <tbody>
    <TR style="background-image: url('img/pw_background_logo.jpg');">
      <td style="width: 435px; height: 112px; text-align: left;"><img style="width: 435px; height: 112px" alt="Logo pCOWeb" src="img/pw_logo.jpg"></td>
      <td style="height: 112px;"><img style="width: 1px; height: 112px;" alt="background" src="img/pw_background_logo.jpg" border="0"></td>
      <td style="width: 182px; height: 112px; text-align: right;"><a href="http://www.carel.com" target="_blank"><img style="width: 182px; height: 112px;" alt="Logo Carel" src="img/pw_logo_carel.jpg" border="0"></a></td>
    </TR>
    <TR style="height: 4px; background-image: url('img/pw_shadow.jpg')">
     <td colspan="3" rowspan="1"><img style="width: 1px; height: 4px" alt="Shadow" src="img/pw_shadow.jpg" border="0"></td>
    </TR>
  </tbody>
</table>
<center>

EOF

if [ "$updated" = "1" ]; then

cat << EOF

<div style="padding-top: 10px; font-size: 16px; font-weight: bold">
All files has been updated<br>
Close this window and press the link you need on "logger" page<br>
</div>

<br><br>

<div style="text-decoration: none; padding-left: 10px; padding-bottom: 10px; border: 0px none 0; vertical-align: bottom; text-decoration: none;">
  <a href="javascript:window.close();">Close Window</a>
</div>

EOF

else

cat << EOF

<div style="padding-top: 10px; font-size: 16px; font-weight: bold">
Please wait while pCOWeb's generating csv files.<br>
This operation could take one minute
</div>
<br><br>
<img style="width: 101px; height: 11px" alt="progressbar" src="img/pw_progbar.gif" border="0">

EOF

fi

cat << EOF

</center>
</body>
</html>

EOF

if [ "$updated" != "1" ]; then

app=logger
sig=SIGUSR1

echo "do_kill?$app&-$sig" > /dev/httpsvc
cat /dev/httpsvcrep > /dev/null

fi
