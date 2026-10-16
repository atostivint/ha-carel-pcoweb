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
  <LINK rel="stylesheet" href="../http/style/style.css" type="text/css">
<title>diagnostic</title>
</head>
<body bgcolor='#ffffff' style="margin: 0px; border: 0px; padding: 0px;">
<table style="width: 100%; border: 0px; vertical-align: middle;" cellpadding="0" cellspacing="0">
  <tbody>
    <tr>
      <td style="width: 300px; height: 50px; text-align: left;"></td>
      <td style="height: 50px;"></td>
      <td style="width: 400px; height: 50px; text-align: right;"></td>
    </TR>
     <td colspan="3" rowspan="1"></td>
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
Please wait generating csv files.<br>
This operation could take one minute
</div>
<br><br>
<img style="width: 101px; height: 11px" alt="progressbar" src="../http/index_img/progbar.gif" border="0">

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