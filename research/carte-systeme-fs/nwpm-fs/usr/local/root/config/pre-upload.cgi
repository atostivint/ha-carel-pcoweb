#!/bin/sh

cat "carel.inc.html"
echo "
<center>
<h1>Preparing board for upload.. please wait..</h1><br>
<div style='color: black; font-size: 20px'>Shutting down unused services...</div>
<div style='color: red; font-size: 20px'>!!TAKE CARE!!<br>
Even if you stop the upload procedure,<br>
you must restart the card in order to restore all the card's functionalities.</div>
</center>
"
echo "preupload" > /dev/httpsvc
sleep 1
cat /dev/httpsvcrep

echo "
</div>
  <div style='text-decoration: none; padding-left: 10px; padding-bottom: 10px; border: 0px none 0; vertical-align: bottom; text-align: center; text-decoration: none;'>
  <a href='javascript:window.close();'>Close Window</a>
</div>
</body>
</html>
"
