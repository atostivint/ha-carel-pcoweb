#!/bin/sh


echo "setattrib" > /dev/httpsvc
if [ $? -ne 0 ]; then
    echo "<html><h1>Error changing directories attribues.</h1><h2>Unable to write to device</h2></html>"
    exit 0
fi

sleep 2
cat carel.inc.html

echo "
<h1>Change Attributes result:</h1>
Note: Error if directories/files contain spaces in the names<br>
<pre>
"
cat /dev/httpsvcrep
echo "</pre>"

echo "
</div>
  <div style='text-decoration: none; padding-left: 10px; padding-bottom: 10px; border: 0px none 0; vertical-align: bottom; text-align: center; text-decoration: none;'>
  <a href='javascript:window.close();'>Close Window</a>
</div>
</body>
</html>"
