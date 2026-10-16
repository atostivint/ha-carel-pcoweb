#!/bin/sh

#  Show the directory tree
cat pw_plugins.inc.html

tree=$(find /usr/local/root/http/plugins/ -type f -name \*.html -printf "%p|" -or -type f -name \*.htm -printf "%p|")
p=${tree%%"|"*}
tree=${tree#*"|"}

echo "<div style=\"padding: 10px; border: 0px; margin: 0px; font-weight: bold; color: #000000\">Plugins found</div>"
echo "<ul>"
if [ -z ${p} ]; then
    echo "<li style=\"list-style-image: none; list-style-type: none\" >No plugins found</li>"
    echo "</ul>"
else
    while [ "$p" != "" ]; do
    title=`grep pluginname $p`
    if [ "${title}" ]; then
	title=${title#*"<!--pluginname="}
        title=${title%%"-->"*}
    else
        title=${p#*'/usr/local/root/http/plugins/'}
    fi
    echo "<li><a href='${p#*'/usr/local/root'}'>$title</a></li>"
    p=${tree%%"|"*}
    tree=${tree#*"|"}
    done
    echo "</ul>"
fi

inst=$(find /usr/local/root/flash/ -type d -name install-plug\* -printf "%p|" -or -type f -name uninstall\* -printf "%p|" 2>/dev/null)

if [ "$inst" != "" ]; then
    echo "<div style=\"padding: 10px; border: 0px; margin: 0px; font-weight: bold; color: #000000\">Plugins installation</div>"
    echo "<ul>"
    echo "	<li><a href=\"/config/scaninstallplugins.cgi\">Install/uninstall plugins</a></li>"
    echo "</ul>"
fi

cat << __EOF__

</div>
</center>
<div id="back-bottom">
(C) Copyright 2003-2008 by Carel S.p.A., Brugine (PD) - Italy. All rights reserved. Contact: <a href="mailto:pcoweb@carel.com">pcoweb@carel.com</a>
</div>

</body>
</html>
__EOF__
exit 0
