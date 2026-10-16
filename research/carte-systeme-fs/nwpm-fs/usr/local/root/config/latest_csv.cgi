#!/bin/sh

FILES_DIR=/usr/local/root/flash/http/log

GZIP_ENABLED=$(grep "gzip_enabled=1" /usr/local/root/flash/etc/sysconfig/logcfg)

if [ ! -z $GZIP_ENABLED ]; then
	LOG_FILE=$FILES_DIR/lastlog.csv.gz
else
	LOG_FILE=$FILES_DIR/lastlog.csv
fi

if [ ! -f $LOG_FILE ]; then

cat << EOF

<!DOCTYPE html PUBLIC "-//W3C//DTD HTML 4.01 Transitional//EN">
<html>
<head>
  <meta content="text/html; charset=ISO-8859-15"
 http-equiv="content-type">
  <title>Error downloading the latest CSV</title>
</head>
<body bgcolor='#ffffff' style="margin: 0px; border: 0px; padding: 0px;">
<table style="width: 100%; border: 0px; vertical-align: middle;" cellpadding="0" cellspacing="0">
  <tbody>
    <tr style="background-image: url('img/pw_background_logo.jpg');">
      <td style="width: 435px; height: 112px; text-align: left;"><img style="width: 435px; height: 112px" alt="Logo pCOWeb" src="img/pw_logo.jpg"></td>
      <td style="height: 112px;"><img style="width: 1px; height: 112px;" alt="background" src="img/pw_background_logo.jpg" border="0"></td>
    </tr>
    <tr style="height: 4px; background-image: url('img/pw_shadow.jpg')">
     <td colspan="2" rowspan="1"><img style="width: 1px; height: 4px" alt="Shadow" src="img/pw_shadow.jpg" border="0"></td>
    </tr>
  </tbody>
</table>

<center>CVS file isn't available!</center>
</body>
</html>
EOF

else

if [ ! -z $GZIP_ENABLED ]; then
	echo "Content-Type: application/x-gzip"
	echo "Content-Disposition: attachment; filename=latest.csv.gz"
else
	echo "Content-Type: text/plain"
	echo "Content-Disposition: attachment; filename=latest.csv"
fi

echo "" #DO NOT REMOVE!! OTHERWISE THE BROWSERS CORRUPT THE FILE

cat $LOG_FILE

fi